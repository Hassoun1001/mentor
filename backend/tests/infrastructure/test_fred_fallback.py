"""FRED adapter: when httpx is blocked by the WAF, the curl fallback runs."""

from __future__ import annotations

from datetime import UTC, datetime

import httpx
import pytest

from mentor.infrastructure.adapters.macro.fred import (
    FredAdapter,
    FredError,
    MacroObservation,
    _parse_csv,
)


class _BlockedClient:
    """Mimics FRED's WAF: every request dies with a protocol error."""

    async def get(self, *args: object, **kwargs: object) -> httpx.Response:
        raise httpx.RemoteProtocolError("StreamReset")

    async def aclose(self) -> None:  # pragma: no cover - interface parity
        pass


async def test_blocked_httpx_falls_back_to_curl(monkeypatch: pytest.MonkeyPatch) -> None:
    adapter = FredAdapter(series_ids=("DGS10",), client=_BlockedClient())  # type: ignore[arg-type]

    called: dict[str, object] = {}

    async def fake_curl(series_id: str, params: dict[str, str]) -> list[MacroObservation]:
        called["series"] = series_id
        called["params"] = params
        return _parse_csv(series_id, "observation_date,DGS10\n2026-01-02,4.25\n")

    monkeypatch.setattr(adapter, "_fetch_via_curl", fake_curl)
    obs = await adapter._fetch_one(
        "DGS10", start=datetime(2026, 1, 1, tzinfo=UTC), end=datetime(2026, 1, 5, tzinfo=UTC)
    )
    assert called["series"] == "DGS10"
    assert len(obs) == 1 and obs[0].value == 4.25


async def test_missing_curl_binary_raises_frederror(monkeypatch: pytest.MonkeyPatch) -> None:
    adapter = FredAdapter(series_ids=("DGS10",), client=_BlockedClient())  # type: ignore[arg-type]

    async def no_curl(*args: object, **kwargs: object) -> object:
        raise FileNotFoundError("curl")

    monkeypatch.setattr("asyncio.create_subprocess_exec", no_curl)
    with pytest.raises(FredError, match="curl is unavailable"):
        await adapter._fetch_one(
            "DGS10",
            start=datetime(2026, 1, 1, tzinfo=UTC),
            end=datetime(2026, 1, 5, tzinfo=UTC),
        )


class _StatusClient:
    """Answers every request with a fixed HTTP status and counts the calls."""

    def __init__(self, status: int) -> None:
        self.status = status
        self.calls = 0

    async def get(self, *args: object, **kwargs: object) -> httpx.Response:
        self.calls += 1
        return httpx.Response(self.status, text="blocked")

    async def aclose(self) -> None:  # pragma: no cover - interface parity
        pass


async def _no_sleep(_: float) -> None:
    return None


_START = datetime(2026, 1, 1, tzinfo=UTC)
_END = datetime(2026, 1, 5, tzinfo=UTC)


async def test_http_403_falls_back_to_curl(monkeypatch: pytest.MonkeyPatch) -> None:
    # Regression: a WAF 403 used to be treated as definitive, so one blocked
    # DGS2 request failed the whole FRED refresh without trying curl.
    client = _StatusClient(403)
    adapter = FredAdapter(series_ids=("DGS2",), client=client)  # type: ignore[arg-type]

    async def fake_curl(series_id: str, params: dict[str, str]) -> list[MacroObservation]:
        return _parse_csv(series_id, "observation_date,DGS2\n2026-01-02,3.90\n")

    monkeypatch.setattr(adapter, "_fetch_via_curl", fake_curl)
    obs = await adapter._fetch_one("DGS2", start=_START, end=_END)
    assert client.calls == 1
    assert len(obs) == 1 and obs[0].value == 3.90


async def test_http_403_retries_until_exhausted(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _StatusClient(403)
    adapter = FredAdapter(series_ids=("DGS2",), client=client)  # type: ignore[arg-type]
    curl_calls = 0

    async def blocked_curl(series_id: str, params: dict[str, str]) -> list[MacroObservation]:
        nonlocal curl_calls
        curl_calls += 1
        raise FredError("FRED curl fallback failed for DGS2: 403")

    monkeypatch.setattr(adapter, "_fetch_via_curl", blocked_curl)
    monkeypatch.setattr("mentor.infrastructure.adapters.macro.fred.asyncio.sleep", _no_sleep)
    with pytest.raises(FredError, match="after 3 attempts"):
        await adapter._fetch_one("DGS2", start=_START, end=_END, max_retries=3)
    assert client.calls == 3 and curl_calls == 3


async def test_http_404_stays_definitive(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _StatusClient(404)
    adapter = FredAdapter(series_ids=("NOPE",), client=client)  # type: ignore[arg-type]

    async def unexpected_curl(series_id: str, params: dict[str, str]) -> list[MacroObservation]:
        raise AssertionError("a 404 must not reach the curl fallback")

    monkeypatch.setattr(adapter, "_fetch_via_curl", unexpected_curl)
    with pytest.raises(FredError, match="returned 404"):
        await adapter._fetch_one("NOPE", start=_START, end=_END)
    assert client.calls == 1
