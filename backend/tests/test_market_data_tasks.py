from collections.abc import Generator
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from celery.schedules import crontab
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings
from app.database.base import Base
from app.models.asset import Asset
from app.models.enums import MarketType, Timeframe
from app.models.indicator_result import IndicatorResult
from app.models.price_candle import PriceCandle
from app.models.smc_event import SMCEvent
from app.repositories.price_candle_repository import (
    PriceCandleRepository,
    use_closed_candles_only,
)
from app.services.market_data.providers.base import ProviderCapabilities, RawCandle
from app.workers import market_data_tasks

_TABLES = [Asset.__table__, PriceCandle.__table__, IndicatorResult.__table__, SMCEvent.__table__]


@pytest.fixture
def session_factory(
    monkeypatch: pytest.MonkeyPatch,
) -> Generator[sessionmaker[Session], None, None]:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine, tables=_TABLES)
    factory = sessionmaker(bind=engine, autocommit=False, autoflush=False, class_=Session)

    monkeypatch.setattr(market_data_tasks, "SessionLocal", factory)
    yield factory


def test_register_market_data_schedule_has_one_entry_per_timeframe() -> None:
    schedule = market_data_tasks.register_market_data_schedule()

    assert len(schedule) == len(Timeframe)
    for entry in schedule.values():
        assert entry["task"] == "market_data.collect_for_timeframe"


def test_h1_and_m15_are_collected_just_after_their_candles_close() -> None:
    """ADR-166 - signal generation (minute 3) and M15 confirmation (3, 18, 33,
    48) must read the candle that just closed, not one up to an interval old."""
    schedule = market_data_tasks.register_market_data_schedule()

    h1 = schedule["collect-market-data-h1"]["schedule"]
    m15 = schedule["collect-market-data-m15"]["schedule"]
    assert isinstance(h1, crontab)
    assert h1.minute == {1}
    assert isinstance(m15, crontab)
    assert m15.minute == {1, 16, 31, 46}
    # Everything else keeps its interval.
    m5 = market_data_tasks.BEAT_SCHEDULE_SECONDS[Timeframe.M5]
    assert schedule["collect-market-data-m5"]["schedule"] == m5


def test_an_operator_override_keeps_its_interval(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "market_data_collection_interval_overrides", {"M15": 600.0})

    assert market_data_tasks.schedule_for(Timeframe.M15, 600.0) == 600.0


def test_a_raised_floor_keeps_its_interval() -> None:
    """A floor above the candle length is a quota decision the alignment must
    not quietly override."""
    assert market_data_tasks.schedule_for(Timeframe.M15, 1200.0) == 1200.0


def test_collect_market_data_task_persists_candles_for_active_assets(
    session_factory: sessionmaker[Session],
) -> None:
    with session_factory() as session:
        session.add(Asset(symbol="EURUSD", name="Euro / US Dollar", market_type=MarketType.FOREX))
        session.add(
            Asset(
                symbol="INACTIVE",
                name="Inactive Asset",
                market_type=MarketType.FOREX,
                is_active=False,
            )
        )
        session.commit()

    market_data_tasks.collect_market_data_task(Timeframe.M1.value)

    with session_factory() as session:
        repo = PriceCandleRepository(session)
        assert repo._count(repo._query()) > 0


# --- ADR-171: collection windows overlap between runs ---


def test_every_collection_window_spans_several_runs() -> None:
    """A window no longer than the time between runs loses every candle the
    provider has not published yet when a run happens - production lost about
    40% of M1 candles this way on the 300s floor."""
    for timeframe, interval in market_data_tasks.BEAT_SCHEDULE_SECONDS.items():
        assert market_data_tasks.lookback_for(timeframe) >= timedelta(seconds=interval * 3)


def test_m1_on_a_slower_schedule_fetches_three_runs_back() -> None:
    interval = market_data_tasks.BEAT_SCHEDULE_SECONDS[Timeframe.M1]

    assert market_data_tasks.lookback_for(Timeframe.M1) == max(
        timedelta(minutes=5), timedelta(seconds=interval * 3)
    )


def test_timeframes_run_once_per_candle_keep_their_candle_based_window() -> None:
    assert market_data_tasks.lookback_for(Timeframe.H1) == timedelta(hours=5)


# --- Phase 9H (ADR-140): collection cadence floor + quota projection ---


def test_build_beat_schedule_seconds_floors_only_timeframes_shorter_than_it() -> None:
    schedule = market_data_tasks.build_beat_schedule_seconds(400.0)

    # Shorter than the floor: raised to the floor.
    assert schedule[Timeframe.M1] == 400.0
    assert schedule[Timeframe.M5] == 400.0
    # Already longer than the floor: unaffected.
    assert schedule[Timeframe.M15] == 900.0
    assert schedule[Timeframe.M30] == 1800.0
    assert schedule[Timeframe.H1] == 3600.0
    assert schedule[Timeframe.H4] == 14400.0
    assert schedule[Timeframe.D1] == 86400.0


def test_build_beat_schedule_seconds_changing_floor_changes_schedule() -> None:
    low_floor = market_data_tasks.build_beat_schedule_seconds(60.0)
    high_floor = market_data_tasks.build_beat_schedule_seconds(600.0)

    assert low_floor[Timeframe.M1] == 60.0
    assert high_floor[Timeframe.M1] == 600.0
    assert low_floor[Timeframe.M15] == high_floor[Timeframe.M15] == 900.0


def test_market_data_min_collection_interval_seconds_default_is_300() -> None:
    """Guards the default deliberately - a future edit to this value should
    be a conscious choice, not an accidental one (Phase 9H spec §6)."""
    assert settings.market_data_min_collection_interval_seconds == 300.0


def test_projected_daily_requests_per_asset_matches_the_floored_schedule() -> None:
    """Computed independently from `BEAT_SCHEDULE_SECONDS` (module-level,
    built from the real default floor) across *all nine* `Timeframe`
    values - not just the six the build spec's own table enumerated (it
    omitted M30/W1/MN). See the report-back note on this discrepancy."""
    expected = sum(
        86_400 / interval for interval in market_data_tasks.BEAT_SCHEDULE_SECONDS.values()
    )
    assert market_data_tasks.projected_daily_requests_per_asset() == pytest.approx(expected)
    # Sanity-check against the floored per-timeframe run counts directly.
    assert market_data_tasks.projected_daily_requests_per_asset() == pytest.approx(
        288 + 288 + 96 + 48 + 24 + 6 + 1 + (86_400 / 604_800) + (86_400 / 2_592_000)
    )


class _RecordingLogger:
    def __init__(self) -> None:
        self.warnings: list[tuple[str, dict[str, object]]] = []
        self.infos: list[tuple[str, dict[str, object]]] = []

    def warning(self, event: str, **kwargs: object) -> None:
        self.warnings.append((event, kwargs))

    def info(self, event: str, **kwargs: object) -> None:
        self.infos.append((event, kwargs))


def test_log_quota_projection_warns_when_projection_exceeds_the_daily_cap(
    session_factory: sessionmaker[Session],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with session_factory() as session:
        session.add(Asset(symbol="EURUSD", name="Euro / US Dollar", market_type=MarketType.FOREX))
        session.add(Asset(symbol="XAUUSD", name="Gold / US Dollar", market_type=MarketType.METAL))
        session.commit()

    recorder = _RecordingLogger()
    monkeypatch.setattr(market_data_tasks, "logger", recorder)
    monkeypatch.setattr(settings, "market_data_rate_limits_per_day", {"twelve_data": 800.0})

    market_data_tasks.log_quota_projection()

    assert len(recorder.warnings) == 1
    event, fields = recorder.warnings[0]
    assert event == "market_data.quota_projection_exceeds_limit"
    assert fields["provider"] == "twelve_data"
    assert fields["active_asset_count"] == 2
    assert not recorder.infos


def test_log_quota_projection_does_not_warn_when_projection_is_under_the_cap(
    session_factory: sessionmaker[Session],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with session_factory() as session:
        session.add(Asset(symbol="EURUSD", name="Euro / US Dollar", market_type=MarketType.FOREX))
        session.commit()

    recorder = _RecordingLogger()
    monkeypatch.setattr(market_data_tasks, "logger", recorder)
    monkeypatch.setattr(settings, "market_data_rate_limits_per_day", {"twelve_data": 800.0})

    market_data_tasks.log_quota_projection()

    assert not recorder.warnings
    assert len(recorder.infos) == 1
    assert recorder.infos[0][0] == "market_data.quota_projection"


def test_build_beat_schedule_applies_timeframe_overrides() -> None:
    """ADR-141: an override wins over both the timeframe's own duration
    and the ADR-140 floor - including going *faster* than the floor,
    which is the only lever on signal SL/TP detection latency."""
    schedule = market_data_tasks.build_beat_schedule_seconds(300.0, {"M1": 150.0, "m5": 1800.0})

    assert schedule[Timeframe.M1] == 150.0
    assert schedule[Timeframe.M5] == 1800.0  # lowercase key accepted too
    assert schedule[Timeframe.M15] == 900.0  # untouched, still duration-vs-floor


def test_build_beat_schedule_ignores_unknown_and_non_positive_overrides() -> None:
    """Operator-supplied config read at import time - a typo or a bad
    value must never stop the worker from starting."""
    schedule = market_data_tasks.build_beat_schedule_seconds(
        300.0, {"NOT_A_TIMEFRAME": 60.0, "M30": 0.0, "H1": -5.0}
    )

    assert schedule[Timeframe.M30] == 1800.0
    assert schedule[Timeframe.H1] == 3600.0
    assert len(schedule) == len(Timeframe)


def test_recommended_override_stays_within_twelve_data_daily_cap() -> None:
    """The concrete tuning ADR-141 recommends: M1 twice as fresh as the
    300s floor, paid for by slowing M5/M15/M30 - which the signal
    pipeline does not use for price monitoring - at no extra quota cost.
    Pinned as a test so a future edit can't silently reintroduce the
    2026-08-07 over-cap outage (ADR-140)."""
    seconds_per_day = 86_400
    schedule = market_data_tasks.build_beat_schedule_seconds(
        300.0, {"M1": 150.0, "M5": 1800.0, "M15": 1800.0, "M30": 1800.0}
    )
    projected = sum(seconds_per_day / interval for interval in schedule.values())

    assert projected <= 800  # Twelve Data free-tier daily cap
    assert schedule[Timeframe.M1] == 150.0


# --- ADR-180: a completed D1 candle must hold its final values ---


def test_d1_is_collected_just_after_the_day_closes() -> None:
    """A free-running 24h interval collected D1 at 09:44 UTC on production,
    so the bar for day D was first stored while still forming and only
    refreshed 24h later - every decision between 00:00 and 09:44 read that
    forming snapshot as a completed day."""
    schedule = market_data_tasks.register_market_data_schedule()

    d1 = schedule["collect-market-data-d1"]["schedule"]
    assert isinstance(d1, crontab)
    assert (d1.minute, d1.hour) == ({1}, {21})
    # H1 and H4 keep what they had, and the daily quota is unchanged.
    assert schedule["collect-market-data-h4"]["schedule"] == (
        market_data_tasks.BEAT_SCHEDULE_SECONDS[Timeframe.H4]
    )
    h1 = schedule["collect-market-data-h1"]["schedule"]
    assert isinstance(h1, crontab) and h1.minute == {1}
    assert market_data_tasks.projected_daily_requests_per_asset() == pytest.approx(751.18, abs=0.01)


def test_a_completed_d1_candle_reads_its_final_values_not_the_forming_snapshot(
    session_factory: sessionmaker[Session], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The exact production case (D1 2026-09-18): stored at 09:44 while the
    day was still forming, close 4380.74, against 4377.25 final."""
    day = datetime(2026, 9, 18, tzinfo=UTC)
    with session_factory() as session:
        asset = Asset(symbol="XAUUSD", name="Gold", market_type=MarketType.METAL)
        session.add(asset)
        session.flush()
        session.add(
            PriceCandle(
                asset_id=asset.id,
                timeframe=Timeframe.D1,
                timestamp=day,
                open=Decimal("4341.82692"),
                high=Decimal("4399.21898"),
                low=Decimal("4335.00954"),
                close=Decimal("4380.74294"),  # the forming snapshot
            )
        )
        session.commit()

    final = RawCandle(
        symbol="XAUUSD",
        timeframe=Timeframe.D1,
        timestamp=day,
        open=4341.82692,
        high=4399.21898,
        low=4335.00954,
        close=4377.24525,  # what the day actually closed at
        volume=None,
    )
    monkeypatch.setattr(
        market_data_tasks, "get_market_data_providers", lambda: [_StubProvider([final])]
    )

    # The 21:01 run of the same day, after the day has really closed.
    market_data_tasks.collect_market_data_task(Timeframe.D1.value)

    with session_factory() as session:
        # A decision the next morning, reading completed candles only.
        use_closed_candles_only(session, datetime(2026, 9, 19, 0, 3, tzinfo=UTC))
        asset_id = session.query(Asset).one().id
        latest = PriceCandleRepository(session).get_latest(asset_id, Timeframe.D1)

    assert latest is not None
    assert latest.timestamp.replace(tzinfo=UTC) == day
    assert latest.close == Decimal("4377.24525")


@dataclass
class _StubProvider:
    """Minimal provider: returns the candles it was given, for any window."""

    candles: list[RawCandle]
    name: str = "stub"

    def get_candles(
        self, symbol: str, timeframe: Timeframe, start: datetime, end: datetime
    ) -> list[RawCandle]:
        return self.candles

    def health_check(self) -> bool:
        return True

    def capabilities(self) -> ProviderCapabilities:
        return ProviderCapabilities(
            supported_timeframes=frozenset(Timeframe),
            supported_market_types=frozenset(MarketType),
        )
