from datetime import UTC, datetime, timedelta

import structlog
from celery.schedules import crontab

from app.config import settings
from app.database.session import SessionLocal
from app.dependencies.market_data import get_market_data_providers
from app.models.enums import Timeframe
from app.repositories.asset_repository import AssetRepository
from app.repositories.price_candle_repository import PriceCandleRepository
from app.services.market_data.candle_validator import CandleValidator
from app.services.market_data.timeframe_utils import TIMEFRAME_DURATIONS
from app.services.market_data_service import MarketDataService
from app.workers.celery_app import celery_app

logger = structlog.get_logger(__name__)

# A small lookback multiplier so a run that's late (or a missed tick) still
# catches up on the intervening candles - the collection itself is
# idempotent (PriceCandleRepository.upsert), so re-fetching overlap is safe.
_LOOKBACK_INTERVALS = 5
# ADR-171 - and never less than this many of the timeframe's own run
# intervals, so a candle the provider has not published yet at one run is
# still inside the window of the next ones.
_LOOKBACK_RUNS = 3


def build_beat_schedule_seconds(
    min_interval_seconds: float,
    overrides: dict[str, float] | None = None,
) -> dict[Timeframe, float]:
    """Celery Beat interval (seconds) per timeframe - shorter timeframes are
    polled more often, matching how often a new candle actually forms, but
    never more often than `min_interval_seconds` (Phase 9H, ADR-140) -
    timeframes already longer than the floor are unaffected by `max()`
    here. A plain function, not just a module-level dict comprehension, so
    the floor's effect on the schedule is directly testable without
    reimporting the module for a different setting value.

    ADR-141: `overrides` (keyed by `Timeframe` value, e.g. `"M1"`) wins
    over both the timeframe's own duration and the floor - it is the
    operator's deliberate opt-out, including going *faster* than the
    floor, which is the only lever on signal SL/TP detection latency.
    An unrecognised key is ignored rather than raising: this is
    operator-supplied config read at import time, and a typo must not
    prevent the worker from starting. `log_quota_projection` remains the
    guard that makes an over-budget schedule visible."""
    schedule = {
        timeframe: max(duration.total_seconds(), min_interval_seconds)
        for timeframe, duration in TIMEFRAME_DURATIONS.items()
    }
    for key, interval in (overrides or {}).items():
        try:
            # `Timeframe`'s values are lowercase (`"m1"`), but an
            # operator writing this config by hand will naturally type
            # `"M1"` - accept both rather than silently ignoring the
            # more likely spelling.
            timeframe = Timeframe(key.lower())
        except ValueError:
            logger.warning("market_data.unknown_timeframe_override", timeframe=key)
            continue
        if interval <= 0:
            logger.warning(
                "market_data.invalid_timeframe_override", timeframe=key, interval_seconds=interval
            )
            continue
        schedule[timeframe] = interval
    return schedule


#: Built from the configured floor at import time - this is what
#: `register_market_data_schedule` actually registers with Celery Beat.
BEAT_SCHEDULE_SECONDS: dict[Timeframe, float] = build_beat_schedule_seconds(
    settings.market_data_min_collection_interval_seconds,
    settings.market_data_collection_interval_overrides,
)

def lookback_for(timeframe: Timeframe) -> timedelta:
    """How far back one collection run fetches (ADR-171).

    `_LOOKBACK_INTERVALS` candles alone was only enough while each timeframe
    ran once per candle. On the 300s floor (ADR-140) M1 runs every five
    minutes, so a five-minute window left no overlap: the newest two minutes,
    not yet published by Twelve Data at each run, fell outside the next run's
    window and were never stored - about 40% of M1 candles. Spanning several
    runs fixes that at no quota cost: it is still one request per run."""
    by_candles = TIMEFRAME_DURATIONS[timeframe] * _LOOKBACK_INTERVALS
    by_runs = timedelta(seconds=BEAT_SCHEDULE_SECONDS[timeframe] * _LOOKBACK_RUNS)
    return max(by_candles, by_runs)


#: Seconds in a day - named rather than inlined as `86400` in the
#: projection arithmetic below.
_SECONDS_PER_DAY = 86_400


def projected_daily_requests_per_asset() -> float:
    """Sum of Beat runs/day across every timeframe, one request per asset
    per run (Phase 9H, ADR-140) - the same arithmetic that revealed the
    original cadence bug, kept as a real function so it can both be tested
    and reused for the startup warning below."""
    return sum(_SECONDS_PER_DAY / interval for interval in BEAT_SCHEDULE_SECONDS.values())


def log_quota_projection() -> None:
    """Startup-time recurrence guard (Phase 9H §4, ADR-140): this class of
    bug (a schedule that cannot fit its provider's documented daily cap) has
    now happened twice - here, and in news ingestion (`5ca5985`) - both set
    by cadence intuition rather than checked against the cap. Logs the
    projected daily request count for the *current* active-asset count
    against every provider that declares a daily limit, at WARNING if it
    would exceed that limit. Deliberately not a budget-aware scheduler -
    just a visible number an operator can act on."""
    session = SessionLocal()
    try:
        active_asset_count = len(AssetRepository(session).list_active(limit=1000))
    finally:
        session.close()

    per_asset = projected_daily_requests_per_asset()
    projected = per_asset * active_asset_count

    for provider_name, daily_limit in settings.market_data_rate_limits_per_day.items():
        if projected > daily_limit:
            logger.warning(
                "market_data.quota_projection_exceeds_limit",
                provider=provider_name,
                projected_requests_per_day=projected,
                daily_limit=daily_limit,
                active_asset_count=active_asset_count,
                requests_per_asset_per_day=per_asset,
            )
        else:
            logger.info(
                "market_data.quota_projection",
                provider=provider_name,
                projected_requests_per_day=projected,
                daily_limit=daily_limit,
                active_asset_count=active_asset_count,
                requests_per_asset_per_day=per_asset,
            )


@celery_app.task(name="market_data.collect_for_timeframe")  # type: ignore[untyped-decorator]
def collect_market_data_task(timeframe_value: str) -> None:
    """Single conceptual collection task, parameterized by timeframe
    (docs/38 §9). Celery Beat registers one schedule entry per `Timeframe`
    (see `register_market_data_schedule`), each invoking this same task
    with a different `timeframe_value` and interval - not a separate task
    per timeframe.

    Idempotent (docs/06 §16): re-running for an overlapping window is safe
    because `PriceCandleRepository.upsert` overwrites rather than
    duplicates.
    """
    timeframe = Timeframe(timeframe_value)
    session = SessionLocal()
    try:
        asset_repository = AssetRepository(session)
        service = MarketDataService(
            providers=get_market_data_providers(),
            candle_validator=CandleValidator(),
            price_candle_repository=PriceCandleRepository(session),
        )

        end = datetime.now(UTC)
        start = end - lookback_for(timeframe)

        for asset in asset_repository.list_active(limit=1000):
            service.collect(asset, timeframe, start=start, end=end)

        session.commit()
    finally:
        session.close()


#: ADR-166 - H1 and M15 are collected on the clock, one minute after each
#: candle closes, so signal generation (minute 3) and M15 confirmation
#: (minutes 3, 18, 33, 48) read the candle that just closed. The same
#: number of runs per day as the intervals they replace, so the quota
#: projection above still holds.
_CANDLE_CLOSE_SCHEDULES: dict[Timeframe, crontab] = {
    Timeframe.H1: crontab(minute="1"),
    Timeframe.M15: crontab(minute="1,16,31,46"),
    #: ADR-180 - D1 just after the day really ends. A free-running 24h
    #: interval put the daily collection at 09:44 UTC (production,
    #: 2026-09), so the bar for day D was first stored *while forming* and
    #: only refreshed at 09:44 the next day: every decision between 00:00
    #: and 09:44 read that forming snapshot as a completed day (measured:
    #: D1 2026-09-18 closed 4380.74 in the database against 4377.25
    #: final). Twelve Data's XAUUSD day labelled D runs 21:00 UTC (summer)
    #: / 20:00 (winter) the previous day to the same hour on D - verified
    #: by rebuilding D1 from H1, exact to 0.000. Minute 1 of hour 21 is
    #: therefore just after the close in summer and an hour after it in
    #: winter, in both cases well before a decision may use the bar (the
    #: closed-candle rule releases it at 00:00), and it stays one request
    #: a day. H1 and H4 keep their existing schedules.
    Timeframe.D1: crontab(minute="1", hour="21"),
}


def schedule_for(timeframe: Timeframe, interval_seconds: float) -> crontab | float:
    """The candle-close schedule where one exists, unless the operator
    overrode that timeframe or the floor raised its interval - both are
    deliberate choices this alignment must not silently undo."""
    aligned = _CANDLE_CLOSE_SCHEDULES.get(timeframe)
    overridden = {key.lower() for key in settings.market_data_collection_interval_overrides}
    if (
        aligned is None
        or timeframe.value in overridden
        or interval_seconds != TIMEFRAME_DURATIONS[timeframe].total_seconds()
    ):
        return interval_seconds
    return aligned


def register_market_data_schedule() -> dict[str, dict[str, object]]:
    """Build Celery Beat schedule entries - one per `Timeframe`, all
    invoking the same `collect_market_data_task` (docs/38 §9)."""
    return {
        f"collect-market-data-{timeframe.value}": {
            "task": "market_data.collect_for_timeframe",
            "schedule": schedule_for(timeframe, interval_seconds),
            "args": (timeframe.value,),
        }
        for timeframe, interval_seconds in BEAT_SCHEDULE_SECONDS.items()
    }
