from app.models.enums import Timeframe

_TIMEFRAME_MAP: dict[Timeframe, str] = {
    Timeframe.M1: "1m",
    Timeframe.M5: "5m",
    Timeframe.M15: "15m",
    Timeframe.M30: "30m",
    Timeframe.H1: "1h",
    Timeframe.H4: "4h",
    Timeframe.D1: "1d",
    Timeframe.W1: "1w",
    Timeframe.MN: "1M",
}


def timeframe_to_interval(timeframe: Timeframe) -> str:
    return _TIMEFRAME_MAP[timeframe]


def to_provider_symbol(canonical_symbol: str) -> str | None:
    """Normalize a canonical crypto pair to a Binance pair
    (e.g. BTCUSD -> BTCUSDT, BTC/USDT -> BTCUSDT)."""
    clean = canonical_symbol.strip().upper().replace("/", "").replace("-", "").replace("_", "")
    if clean.endswith("USD") and not clean.endswith("USDT") and not clean.endswith("BUSD"):
        clean = clean + "T"  # BTCUSD -> BTCUSDT
    if len(clean) >= 5:
        return clean
    return None


def from_provider_symbol(provider_symbol: str) -> str:
    """Map Binance symbol back to canonical symbol."""
    sym = provider_symbol.strip().upper()
    if sym.endswith("USDT"):
        return sym[:-1]  # BTCUSDT -> BTCUSD
    return sym
