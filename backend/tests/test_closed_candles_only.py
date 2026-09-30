"""Signals are decided on completed candles only.

The collector stores the candle still forming (Twelve Data returns it). On
production a signal run at minute 3 saw a 1-3-minute-old H1 candle as its
newest one 11 times between 2026-09-10 and 2026-09-17. `use_closed_candles_only`
makes every candle read through a session see only candles closed by a
moment; these tests pin that rule and that nothing else is affected.
"""

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.models.asset import Asset
from app.models.enums import MarketType, Timeframe
from app.models.price_candle import PriceCandle
from app.repositories.price_candle_repository import (
    PriceCandleRepository,
    use_closed_candles_only,
)

_NOW = datetime(2026, 9, 21, 7, 3, tzinfo=UTC)  # the minute-3 signal run


@pytest.fixture
def session():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine, tables=[Asset.__table__, PriceCandle.__table__])
    with Session(engine) as s:
        yield s


def _asset(session: Session) -> Asset:
    asset = Asset(symbol="XAUUSD", name="Gold", market_type=MarketType.METAL)
    session.add(asset)
    session.flush()
    return asset


def _candles(session: Session, asset: Asset, timeframe: Timeframe, opens: list[datetime]) -> None:
    for t in opens:
        session.add(
            PriceCandle(
                asset_id=asset.id,
                timeframe=timeframe,
                timestamp=t,
                open=Decimal("1"),
                high=Decimal("2"),
                low=Decimal("0.5"),
                close=Decimal("1.5"),
            )
        )
    session.flush()


def _h1(session: Session) -> Asset:
    asset = _asset(session)
    # 05:00 and 06:00 have closed by 07:03; 07:00 is still forming.
    _candles(
        session,
        asset,
        Timeframe.H1,
        [_NOW.replace(minute=0) - timedelta(hours=h) for h in (2, 1, 0)],
    )
    return asset


def test_the_forming_candle_is_not_the_newest_completed_one(session) -> None:
    asset = _h1(session)
    use_closed_candles_only(session, _NOW)
    repository = PriceCandleRepository(session)

    latest = repository.get_latest(asset.id, Timeframe.H1)
    assert latest is not None
    assert latest.timestamp.replace(tzinfo=UTC) == datetime(2026, 9, 21, 6, tzinfo=UTC)
    recent = repository.list_recent(asset.id, Timeframe.H1, limit=10)
    assert [c.timestamp.hour for c in recent] == [5, 6]
    in_range = repository.list_range(
        asset.id, Timeframe.H1, start=_NOW - timedelta(days=1), end=_NOW
    )
    assert [c.timestamp.hour for c in in_range] == [5, 6]


def test_a_candle_counts_as_closed_exactly_when_its_period_ends(session) -> None:
    asset = _h1(session)
    use_closed_candles_only(session, datetime(2026, 9, 21, 8, 0, tzinfo=UTC))
    latest = PriceCandleRepository(session).get_latest(asset.id, Timeframe.H1)
    assert latest is not None
    assert latest.timestamp.hour == 7


def test_each_timeframe_uses_its_own_length(session) -> None:
    asset = _asset(session)
    m1_forming = _NOW.replace(second=0)  # 07:03, forming
    _candles(session, asset, Timeframe.M1, [m1_forming - timedelta(minutes=1), m1_forming])
    use_closed_candles_only(session, _NOW)
    latest = PriceCandleRepository(session).get_latest(asset.id, Timeframe.M1)
    assert latest is not None
    assert latest.timestamp.minute == 2


def test_without_the_rule_every_stored_candle_is_seen(session) -> None:
    # Collection, monitoring and charts never set it.
    asset = _h1(session)
    latest = PriceCandleRepository(session).get_latest(asset.id, Timeframe.H1)
    assert latest is not None
    assert latest.timestamp.hour == 7


def test_upserting_a_forming_candle_still_finds_the_stored_row(session) -> None:
    # The collector's upsert must keep updating the forming candle in place.
    asset = _h1(session)
    use_closed_candles_only(session, _NOW)
    forming = _NOW.replace(minute=0)
    existing = PriceCandleRepository(session).get_by_asset_timeframe_timestamp(
        asset.id, Timeframe.H1, forming
    )
    assert existing is not None
