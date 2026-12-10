import json
from datetime import UTC, datetime, timedelta
from typing import Any

import httpx
import pytest

from app.models.enums import MarketType, Timeframe
from app.services.market_data.exceptions import TransientProviderError
from app.services.market_data.providers.binance import (
    BinanceInvalidSymbolError,
    BinanceProvider,
)
from app.services.market_data.providers.binance_symbols import (
    from_provider_symbol,
    timeframe_to_interval,
    to_provider_symbol,
)
from tests.market_data_contract import assert_provider_contract

_SUCCESS_KLINES: list[list[Any]] = [
    [
        1704153600000,  # 2024-01-02 00:00:00 UTC
        "42000.50",
        "43500.00",
        "41800.00",
        "43100.20",
        "1250.45",
        1704239999999,
        "53829100.50",
        15000,
        "600.20",
        "25800000.00",
        "0",
    ],
    [
        1704240000000,  # 2024-01-03 00:00:00 UTC
        "43100.20",
        "44000.00",
        "42900.00",
        "43800.00",
        "980.12",
        1704326399999,
        "42900000.00",
        12000,
        "490.00",
        "21400000.00",
        "0",
    ],
]


def _transport_returning(status_code: int, body: Any) -> httpx.MockTransport:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code, content=json.dumps(body))

    return httpx.MockTransport(handler)


def _provider(transport: httpx.MockTransport) -> BinanceProvider:
    return BinanceProvider(
        base_url="https://api.binance.com",
        timeout=5.0,
        transport=transport,
    )


def test_binance_symbols_mapping() -> None:
    assert to_provider_symbol("BTCUSD") == "BTCUSDT"
    assert to_provider_symbol("BTCUSDT") == "BTCUSDT"
    assert to_provider_symbol("ETH/USD") == "ETHUSDT"
    assert to_provider_symbol("SOL_USDT") == "SOLUSDT"
    assert to_provider_symbol("X") is None
    assert from_provider_symbol("BTCUSDT") == "BTCUSD"
    assert timeframe_to_interval(Timeframe.M1) == "1m"
    assert timeframe_to_interval(Timeframe.H1) == "1h"
    assert timeframe_to_interval(Timeframe.D1) == "1d"


def test_get_candles_parses_successful_response() -> None:
    provider = _provider(_transport_returning(200, _SUCCESS_KLINES))
    now = datetime.now(UTC)
    candles = provider.get_candles("BTCUSD", Timeframe.D1, start=now - timedelta(days=2), end=now)

    assert len(candles) == 2
    assert candles[0].symbol == "BTCUSD"
    assert candles[0].timeframe == Timeframe.D1
    assert candles[0].open == 42000.50
    assert candles[0].high == 43500.00
    assert candles[0].low == 41800.00
    assert candles[0].close == 43100.20
    assert candles[0].volume == 1250.45


def test_get_candles_raises_on_rate_limit() -> None:
    provider = _provider(_transport_returning(429, {"msg": "Too many requests"}))
    now = datetime.now(UTC)
    with pytest.raises(TransientProviderError):
        provider.get_candles("BTCUSD", Timeframe.M1, start=now - timedelta(hours=1), end=now)


def test_get_candles_raises_on_invalid_symbol() -> None:
    provider = _provider(_transport_returning(400, {"code": -1121, "msg": "Invalid symbol."}))
    now = datetime.now(UTC)
    with pytest.raises(BinanceInvalidSymbolError):
        provider.get_candles("BTCUSD", Timeframe.M1, start=now - timedelta(hours=1), end=now)


def test_health_check_success() -> None:
    provider = _provider(_transport_returning(200, {}))
    assert provider.health_check() is True


def test_health_check_failure() -> None:
    provider = _provider(_transport_returning(500, {}))
    assert provider.health_check() is False


def test_capabilities_covers_crypto() -> None:
    provider = _provider(_transport_returning(200, {}))
    caps = provider.capabilities()
    assert caps.supports(Timeframe.M1, market_type=MarketType.CRYPTO) is True
    assert caps.supports(Timeframe.M1, market_type=MarketType.FOREX) is False


def test_binance_provider_satisfies_contract() -> None:
    provider = _provider(_transport_returning(200, _SUCCESS_KLINES))
    start = datetime(2024, 1, 1, tzinfo=UTC)
    end = start + timedelta(days=2)
    assert_provider_contract(provider, "BTCUSD", Timeframe.D1, start, end)
