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


class _ScriptedClient:
    """Plays back one response (or exception) per request, in order."""

    def __init__(self, *script: httpx.Response | Exception) -> None:
        self.script = list(script)
        self.calls: list[dict[str, str]] = []

    async def get(self, *args: object, **kwargs: object) -> httpx.Response:
        params = kwargs.get("params")
        assert isinstance(params, dict)
        self.calls.append(params)
        step = self.script.pop(0)
        if isinstance(step, Exception):
            raise step
        return step

    async def aclose(self) -> None:  # pragma: no cover - interface parity
        pass


def _csv(series_id: str, *rows: str) -> httpx.Response:
    return httpx.Response(200, text="\n".join([f"observation_date,{series_id}", *rows]))


async def test_http_200_parses_without_touching_curl(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _ScriptedClient(_csv("DGS10", "2026-01-02,4.25", "2026-01-05,4.31"))
    adapter = FredAdapter(series_ids=("DGS10",), client=client)  # type: ignore[arg-type]

    async def unexpected_curl(series_id: str, params: dict[str, str]) -> list[MacroObservation]:
        raise AssertionError("a 200 must not reach the curl fallback")

    monkeypatch.setattr(adapter, "_fetch_via_curl", unexpected_curl)
    obs = await adapter._fetch_one("DGS10", start=_START, end=_END)
    assert [o.value for o in obs] == [4.25, 4.31]
    assert client.calls == [{"id": "DGS10", "cosd": "2026-01-01", "coed": "2026-01-05"}]


async def test_http_429_backs_off_and_retries_without_curl(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A rate limit is FRED asking us to slow down, not the WAF refusing the
    # client: retry over httpx after the backoff, never switch transports.
    client = _ScriptedClient(httpx.Response(429), _csv("VIXCLS", "2026-01-02,14.5"))
    adapter = FredAdapter(series_ids=("VIXCLS",), client=client)  # type: ignore[arg-type]
    sleeps: list[float] = []

    async def record_sleep(seconds: float) -> None:
        sleeps.append(seconds)

    async def unexpected_curl(series_id: str, params: dict[str, str]) -> list[MacroObservation]:
        raise AssertionError("a 429 must not reach the curl fallback")

    monkeypatch.setattr(adapter, "_fetch_via_curl", unexpected_curl)
    monkeypatch.setattr("mentor.infrastructure.adapters.macro.fred.asyncio.sleep", record_sleep)
    obs = await adapter._fetch_one("VIXCLS", start=_START, end=_END)
    assert [o.value for o in obs] == [14.5]
    assert len(client.calls) == 2
    assert sleeps == [2.0]


async def test_http_429_exhausted_reports_rate_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _StatusClient(429)
    adapter = FredAdapter(series_ids=("DGS2",), client=client)  # type: ignore[arg-type]

    async def unexpected_curl(series_id: str, params: dict[str, str]) -> list[MacroObservation]:
        raise AssertionError("a 429 must not reach the curl fallback")

    monkeypatch.setattr(adapter, "_fetch_via_curl", unexpected_curl)
    monkeypatch.setattr("mentor.infrastructure.adapters.macro.fred.asyncio.sleep", _no_sleep)
    with pytest.raises(FredError, match="after 2 attempts: rate limited"):
        await adapter._fetch_one("DGS2", start=_START, end=_END, max_retries=2)
    assert client.calls == 2


async def test_block_episode_that_clears_recovers_over_httpx(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The 2026-12-19..21 outage ended this way: blocked on both transports,
    # then a later attempt served 200. The adapter must return that data
    # instead of failing the refresh.
    client = _ScriptedClient(httpx.Response(403), _csv("DGS2", "2026-01-02,3.90"))
    adapter = FredAdapter(series_ids=("DGS2",), client=client)  # type: ignore[arg-type]

    async def blocked_curl(series_id: str, params: dict[str, str]) -> list[MacroObservation]:
        raise FredError("FRED curl fallback failed for DGS2: 403")

    monkeypatch.setattr(adapter, "_fetch_via_curl", blocked_curl)
    monkeypatch.setattr("mentor.infrastructure.adapters.macro.fred.asyncio.sleep", _no_sleep)
    obs = await adapter._fetch_one("DGS2", start=_START, end=_END)
    assert [o.value for o in obs] == [3.90]
    assert len(client.calls) == 2


class _FakeCurl:
    """Stands in for the curl subprocess: fixed exit code, stdout and stderr."""

    def __init__(self, returncode: int, stdout: bytes = b"", stderr: bytes = b"") -> None:
        self.returncode = returncode
        self._out = (stdout, stderr)

    async def communicate(self) -> tuple[bytes, bytes]:
        return self._out


async def test_curl_success_parses_stdout(monkeypatch: pytest.MonkeyPatch) -> None:
    adapter = FredAdapter(series_ids=("DGS10",), client=_BlockedClient())  # type: ignore[arg-type]
    argv: list[object] = []

    async def fake_exec(*args: object, **kwargs: object) -> _FakeCurl:
        argv.extend(args)
        return _FakeCurl(0, stdout=b"observation_date,DGS10\n2026-01-02,4.25\n2026-01-05,.\n")

    monkeypatch.setattr("asyncio.create_subprocess_exec", fake_exec)
    obs = await adapter._fetch_one("DGS10", start=_START, end=_END)
    assert [o.value for o in obs] == [4.25]
    # Fixed binary, no shell, and the URL carries the same query as httpx.
    assert argv[0] == "curl"
    assert argv[-1] == (
        "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10&cosd=2026-01-01&coed=2026-01-05"
    )


async def test_curl_failure_raises_with_truncated_stderr(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    adapter = FredAdapter(series_ids=("DGS2",), client=_BlockedClient())  # type: ignore[arg-type]
    stderr = b"  curl: (22) The requested URL returned error: 403" + b"x" * 500

    async def fake_exec(*args: object, **kwargs: object) -> _FakeCurl:
        return _FakeCurl(22, stderr=stderr)

    monkeypatch.setattr("asyncio.create_subprocess_exec", fake_exec)
    with pytest.raises(FredError) as excinfo:
        await adapter._fetch_via_curl("DGS2", {"id": "DGS2"})
    message = str(excinfo.value)
    assert message.startswith("FRED curl fallback failed for DGS2: curl: (22)")
    detail = message.removeprefix("FRED curl fallback failed for DGS2: ")
    assert len(detail) == 200


async def test_fetch_all_spaces_requests_and_concatenates(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client = _ScriptedClient(
        _csv("DGS2", "2026-01-02,3.90"),
        _csv("DGS10", "2026-01-02,4.25", "2026-01-05,4.31"),
        _csv("VIXCLS"),
    )
    adapter = FredAdapter(series_ids=("DGS2", "DGS10", "VIXCLS"), client=client)  # type: ignore[arg-type]
    sleeps: list[float] = []

    async def record_sleep(seconds: float) -> None:
        sleeps.append(seconds)

    monkeypatch.setattr("mentor.infrastructure.adapters.macro.fred.asyncio.sleep", record_sleep)
    obs = await adapter.fetch_all(start=_START, end=_END)
    assert [(o.series_id, o.value) for o in obs] == [
        ("DGS2", 3.90),
        ("DGS10", 4.25),
        ("DGS10", 4.31),
    ]
    assert [c["id"] for c in client.calls] == ["DGS2", "DGS10", "VIXCLS"]
    # Polite spacing between series, none before the first.
    assert sleeps == [1.0, 1.0]


async def test_fetch_all_stops_at_first_failing_series(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _ScriptedClient(_csv("DGS2", "2026-01-02,3.90"), httpx.Response(404))
    adapter = FredAdapter(series_ids=("DGS2", "NOPE", "VIXCLS"), client=client)  # type: ignore[arg-type]
    monkeypatch.setattr("mentor.infrastructure.adapters.macro.fred.asyncio.sleep", _no_sleep)
    with pytest.raises(FredError, match="returned 404 for NOPE"):
        await adapter.fetch_all(start=_START, end=_END)
    assert [c["id"] for c in client.calls] == ["DGS2", "NOPE"]
