"""Strategy registry tests.

``build_strategy`` turns the backtest API's ``strategy`` name and JSON
``params`` dict into a strategy object, but only its happy path for the
default call was exercised (65% line coverage). These pin the catalogue
the API lists, that an empty params dict yields exactly the class
defaults (so the registry and the dataclasses cannot drift apart), that
every documented parameter is forwarded, that JSON numbers become exact
Decimals rather than binary floats, and that an unknown name is a
``ValidationError`` on the ``strategy`` field rather than a ``KeyError``.
A value that cannot be coerced to a number is likewise a
``ValidationError`` on ``strategy_params``, never a bare ``ValueError``
that the API would surface as a 500.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

import pytest

from mentor.domain.backtest.strategies import STRATEGY_REGISTRY, build_strategy
from mentor.domain.backtest.strategies.buy_and_hold import BuyAndHold
from mentor.domain.backtest.strategies.ma_crossover import MaCrossover
from mentor.domain.backtest.strategies.rsi_reversion import RsiReversion
from mentor.domain.errors import ValidationError
from mentor.domain.instruments import get_instrument

EURUSD = get_instrument("EURUSD")


def test_registry_lists_the_three_strategies_the_api_offers() -> None:
    assert set(STRATEGY_REGISTRY) == {"ma_crossover", "rsi_reversion", "buy_and_hold"}


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("ma_crossover", MaCrossover(instrument=EURUSD)),
        ("rsi_reversion", RsiReversion(instrument=EURUSD)),
        ("buy_and_hold", BuyAndHold(instrument=EURUSD)),
    ],
)
def test_empty_params_build_the_class_defaults(name: str, expected: object) -> None:
    assert build_strategy(name, EURUSD, {}) == expected


def test_ma_crossover_forwards_every_param() -> None:
    strategy = build_strategy(
        "ma_crossover",
        EURUSD,
        {
            "fast_period": 10,
            "slow_period": 30,
            "atr_period": 7,
            "atr_stop_multiple": "1.5",
            "target_rr": "3",
            "quote_to_account_rate": "0.9",
        },
    )

    assert strategy == MaCrossover(
        instrument=EURUSD,
        fast_period=10,
        slow_period=30,
        atr_period=7,
        atr_stop_multiple=Decimal("1.5"),
        target_rr=Decimal("3"),
        quote_to_account_rate=Decimal("0.9"),
    )


def test_rsi_reversion_forwards_every_param() -> None:
    strategy = build_strategy(
        "rsi_reversion",
        EURUSD,
        {
            "rsi_period": 9,
            "oversold": 25,
            "overbought": 75,
            "atr_period": 10,
            "atr_stop_multiple": "2.5",
            "target_rr": "1.5",
            "quote_to_account_rate": "1.1",
        },
    )

    assert strategy == RsiReversion(
        instrument=EURUSD,
        rsi_period=9,
        oversold=Decimal("25"),
        overbought=Decimal("75"),
        atr_period=10,
        atr_stop_multiple=Decimal("2.5"),
        target_rr=Decimal("1.5"),
        quote_to_account_rate=Decimal("1.1"),
    )


def test_buy_and_hold_forwards_the_conversion_rate() -> None:
    strategy = build_strategy("buy_and_hold", EURUSD, {"quote_to_account_rate": "0.85"})

    assert strategy == BuyAndHold(instrument=EURUSD, quote_to_account_rate=Decimal("0.85"))


def test_json_numbers_become_exact_decimals_and_ints() -> None:
    # A JSON body delivers 1.1 as a float and periods possibly as "14";
    # Decimal(1.1) would be 1.100000000000000088817841970012523233890533447265625.
    strategy = build_strategy(
        "ma_crossover",
        EURUSD,
        {"fast_period": "12", "atr_stop_multiple": 1.1, "target_rr": 2.5},
    )

    assert isinstance(strategy, MaCrossover)
    assert strategy.fast_period == 12
    assert strategy.atr_stop_multiple == Decimal("1.1")
    assert strategy.target_rr == Decimal("2.5")


def test_unknown_params_are_ignored() -> None:
    assert build_strategy("buy_and_hold", EURUSD, {"not_a_param": 1}) == BuyAndHold(
        instrument=EURUSD
    )


def test_unknown_strategy_is_a_validation_error_on_the_strategy_field() -> None:
    with pytest.raises(ValidationError, match="unknown strategy: 'martingale'") as excinfo:
        build_strategy("martingale", EURUSD, {})

    assert excinfo.value.field == "strategy"
    assert isinstance(excinfo.value.__cause__, KeyError)


@pytest.mark.parametrize(
    ("name", "params", "cause"),
    [
        ("ma_crossover", {"fast_period": "abc"}, ValueError),
        ("ma_crossover", {"slow_period": None}, TypeError),
        ("ma_crossover", {"atr_stop_multiple": "two"}, InvalidOperation),
        ("rsi_reversion", {"oversold": "low"}, InvalidOperation),
        ("buy_and_hold", {"quote_to_account_rate": ""}, InvalidOperation),
    ],
)
def test_non_numeric_param_is_a_validation_error_on_the_params_field(
    name: str, params: dict[str, object], cause: type[Exception]
) -> None:
    # Regression: these escaped as bare ValueError / TypeError /
    # InvalidOperation, which the API turns into a 500 and a Traceback.
    with pytest.raises(ValidationError, match=f"invalid params for '{name}'") as excinfo:
        build_strategy(name, EURUSD, params)

    assert excinfo.value.field == "strategy_params"
    assert isinstance(excinfo.value.__cause__, cause)
