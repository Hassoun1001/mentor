"""RSI mean-reversion strategy tests.

``RsiReversion`` is one of the two baselines the backtest comparison view
offers, but only its registry entry was exercised (38% line coverage).
These pin the warm-up guard, the one-position-at-a-time rule, the
oversold-long / overbought-short / neutral split, the ATR stop and R:R
target geometry, and the risk-based sizing that must match the live
risk engine.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal

from mentor.domain.backtest import CostModel, compute_metrics, run_backtest
from mentor.domain.backtest.market_view import MarketView
from mentor.domain.backtest.orders import Position
from mentor.domain.backtest.strategies.rsi_reversion import RsiReversion
from mentor.domain.backtest.strategy import StrategyContext
from mentor.domain.instruments import get_instrument
from mentor.domain.market.bars import PriceBar, Timeframe
from mentor.domain.money import Money
from mentor.domain.risk.position_sizing import Direction

EURUSD = get_instrument("EURUSD")
START = datetime(2026, 1, 1, tzinfo=UTC)
BASE = Decimal("1.0800")
HALF_RANGE = Decimal("0.0010")


def _bars(closes: list[Decimal]) -> tuple[PriceBar, ...]:
    # Every bar spans close ± 10 pips; with steps under 10 pips the true
    # range is the bar's own 20-pip span, so ATR is exactly 0.0020.
    return tuple(
        PriceBar(
            symbol="EURUSD",
            timeframe=Timeframe.H1,
            ts=START + timedelta(hours=i),
            open=close,
            high=close + HALF_RANGE,
            low=close - HALF_RANGE,
            close=close,
            volume=Decimal("100"),
            source="test",
        )
        for i, close in enumerate(closes)
    )


def _trend(n: int, step: Decimal) -> list[Decimal]:
    return [BASE + step * Decimal(i) for i in range(n)]


def _ctx(
    closes: list[Decimal],
    *,
    equity: str = "10000",
    open_positions: tuple[Position, ...] = (),
) -> StrategyContext:
    bars = _bars(closes)
    return StrategyContext(
        view=MarketView(_bars=bars, _current_index=len(bars) - 1),
        open_positions=open_positions,
        account_equity=Money.of(equity, "USD"),
        risk_per_trade_fraction=Decimal("0.01"),
        state={},
    )


STRATEGY = RsiReversion(instrument=EURUSD)


def test_name_describes_its_parameters() -> None:
    assert STRATEGY.name == "rsi_reversion(14, 30/70, atr=14×2)"
    assert STRATEGY.initial_state() == {}


def test_waits_until_both_indicators_have_their_lookback() -> None:
    # Needs max(rsi, atr) + 2 = 16 bars before it will act.
    assert STRATEGY.on_bar(_ctx(_trend(15, Decimal("-0.0003")))) == []
    assert STRATEGY.on_bar(_ctx(_trend(16, Decimal("-0.0003")))) != []


def test_oversold_plans_a_long_with_atr_stop_and_rr_target() -> None:
    closes = _trend(40, Decimal("-0.0003"))  # every bar down: RSI 0
    (intent,) = STRATEGY.on_bar(_ctx(closes))

    last = closes[-1]
    assert intent.direction is Direction.LONG
    # ATR 0.0020 × 2 = 40-pip stop; 2R target = 80 pips.
    assert intent.stop_price == last - Decimal("0.0040")
    assert intent.target_price == last + Decimal("0.0080")
    # 1% of 10,000 = 100 USD over 40 pips × 10 USD/pip/lot = 0.25 lots.
    assert intent.size_lots == Decimal("0.25")
    assert intent.reason == "RSI 0 — oversold bounce"


def test_overbought_plans_a_short_mirrored_around_entry() -> None:
    closes = _trend(40, Decimal("0.0003"))  # every bar up: RSI 100
    (intent,) = STRATEGY.on_bar(_ctx(closes))

    last = closes[-1]
    assert intent.direction is Direction.SHORT
    assert intent.stop_price == last + Decimal("0.0040")
    assert intent.target_price == last - Decimal("0.0080")
    assert intent.size_lots == Decimal("0.25")
    assert intent.reason == "RSI 100 — overbought fade"


def test_neutral_rsi_plans_nothing() -> None:
    # Alternating equal up and down steps hold RSI near 50.
    step = Decimal("0.0003")
    closes = [BASE + (step if i % 2 else Decimal("0")) for i in range(40)]
    assert STRATEGY.on_bar(_ctx(closes)) == []


def test_one_position_at_a_time() -> None:
    closes = _trend(40, Decimal("-0.0003"))
    held = Position(
        direction=Direction.LONG,
        size_lots=Decimal("0.25"),
        entry_price=closes[-2],
        entry_ts=START,
        stop_price=closes[-2] - Decimal("0.0040"),
        target_price=None,
        initial_risk_amount=Decimal("100"),
        reason="already in",
    )
    assert STRATEGY.on_bar(_ctx(closes, open_positions=(held,))) == []


def test_size_below_the_minimum_lot_skips_the_trade() -> None:
    # 1% of 30 USD = 0.30 USD over a 400 USD/lot stop is 0.00075 lots,
    # below the 0.01 minimum: no trade rather than an oversized one.
    closes = _trend(40, Decimal("-0.0003"))
    assert STRATEGY.on_bar(_ctx(closes, equity="30")) == []


def test_flat_market_with_zero_atr_plans_nothing() -> None:
    flat = tuple(
        PriceBar(
            symbol="EURUSD",
            timeframe=Timeframe.H1,
            ts=START + timedelta(hours=i),
            open=BASE,
            high=BASE,
            low=BASE,
            close=BASE,
            volume=Decimal("100"),
            source="test",
        )
        for i in range(40)
    )
    ctx = StrategyContext(
        view=MarketView(_bars=flat, _current_index=len(flat) - 1),
        open_positions=(),
        account_equity=Money.of("10000", "USD"),
        risk_per_trade_fraction=Decimal("0.01"),
        state={},
    )
    assert STRATEGY.on_bar(ctx) == []


def test_trades_end_to_end_through_the_engine() -> None:
    # A steady decline keeps RSI oversold, so the engine fills the long
    # entries it is handed and closes them on stops or at end of data.
    bars = _bars(_trend(120, Decimal("-0.0003")))
    result = run_backtest(
        bars=bars,
        strategy=STRATEGY,
        instrument=EURUSD,
        starting_balance=Money.of("10000", "USD"),
        cost_model=CostModel(),
        risk_per_trade_fraction=Decimal("0.01"),
    )
    metrics = compute_metrics(result)
    assert metrics.trade_count >= 1
    assert all(t.direction is Direction.LONG for t in result.closed_trades)
