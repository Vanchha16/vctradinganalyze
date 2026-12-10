from datetime import UTC, datetime
from typing import Any

import httpx

from app.models.enums import MarketType, Timeframe
from app.services.market_data.exceptions import (
    PermanentProviderError,
    TransientProviderError,
)
from app.services.market_data.providers.base import ProviderCapabilities, RawCandle
from app.services.market_data.providers.binance_http import (
    BinanceHttpClient,
    BinanceTransportError,
)
from app.services.market_data.providers.binance_symbols import (
    timeframe_to_interval,
    to_provider_symbol,
)

_CAPABILITIES = ProviderCapabilities(
    supported_timeframes=frozenset(Timeframe),
    supported_market_types=frozenset({MarketType.CRYPTO}),
    max_lookback=None,
)


class BinanceInvalidSymbolError(PermanentProviderError):
    """The crypto symbol could not be mapped to a Binance trading pair."""


class BinanceProvider:
    """High-capacity Binance spot market data provider for crypto assets."""

    name = "binance"

    def __init__(
        self,
        base_url: str = "https://api.binance.com",
        timeout: float = 10.0,
        *,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._http = BinanceHttpClient(
            base_url=base_url,
            timeout=timeout,
            transport=transport,
        )

    def capabilities(self) -> ProviderCapabilities:
        return _CAPABILITIES

    def health_check(self) -> bool:
        try:
            status_code, _ = self._http.get("/api/v3/ping", {})
            return status_code == 200
        except Exception:
            return False

    def get_candles(
        self, symbol: str, timeframe: Timeframe, start: datetime, end: datetime
    ) -> list[RawCandle]:
        provider_symbol = to_provider_symbol(symbol)
        if provider_symbol is None:
            raise BinanceInvalidSymbolError(
                f"no Binance symbol mapping for canonical symbol {symbol!r}"
            )

        params: dict[str, str | int] = {
            "symbol": provider_symbol,
            "interval": timeframe_to_interval(timeframe),
            "startTime": int(start.timestamp() * 1000),
            "endTime": int(end.timestamp() * 1000),
            "limit": 1000,
        }

        try:
            status_code, body = self._http.get("/api/v3/klines", params)
        except BinanceTransportError as exc:
            raise TransientProviderError(f"binance: {exc}") from exc

        if status_code == 200 and isinstance(body, list):
            return self._parse_candles(symbol, timeframe, body)

        if status_code in (418, 429):
            raise TransientProviderError(f"binance rate limit hit (status {status_code})")

        if status_code == 400:
            msg = body.get("msg", "Invalid symbol or parameter") if isinstance(body, dict) else ""
            raise BinanceInvalidSymbolError(f"binance rejected request: {msg}")

        raise PermanentProviderError(f"binance unexpected status {status_code}: {body}")

    def _parse_candles(
        self, symbol: str, timeframe: Timeframe, rows: list[list[Any]]
    ) -> list[RawCandle]:
        candles: list[RawCandle] = []
        for row in rows:
            if len(row) < 6:
                continue
            open_time_ms = int(row[0])
            ts = datetime.fromtimestamp(open_time_ms / 1000, tz=UTC)
            candles.append(
                RawCandle(
                    symbol=symbol,
                    timeframe=timeframe,
                    timestamp=ts,
                    open=float(row[1]),
                    high=float(row[2]),
                    low=float(row[3]),
                    close=float(row[4]),
                    volume=float(row[5]) if row[5] is not None else None,
                )
            )
        return candles
