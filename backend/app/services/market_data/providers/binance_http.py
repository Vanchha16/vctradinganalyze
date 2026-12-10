from typing import Any

import httpx


class BinanceTransportError(Exception):
    """A network-level failure (timeout, connection error, malformed response body)."""


class BinanceHttpClient:
    """Isolates raw HTTP transport for the Binance Public Market Data API."""

    def __init__(
        self,
        base_url: str = "https://api.binance.com",
        timeout: float = 10.0,
        *,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._client = httpx.Client(
            base_url=base_url,
            timeout=timeout,
            transport=transport,
        )

    def get(self, path: str, params: dict[str, str | int]) -> tuple[int, Any]:
        try:
            response = self._client.get(path, params=params)
        except httpx.HTTPError as exc:
            raise BinanceTransportError(str(exc)) from exc

        try:
            body = response.json()
        except ValueError as exc:
            raise BinanceTransportError(f"invalid JSON response: {exc}") from exc

        return response.status_code, body

    def close(self) -> None:
        self._client.close()
