import uuid
from collections.abc import Sequence
from datetime import datetime

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.models.enums import Timeframe
from app.models.price_candle import PriceCandle
from app.repositories.base import BaseRepository
from app.services.market_data.timeframe_utils import TIMEFRAME_DURATIONS

#: `Session.info` key holding the moment by which a candle must have closed
#: to be read. Set per session, not per repository, because every engine in
#: the signal pipeline builds its own repository from the one session.
_CLOSED_BY_KEY = "candles_closed_by"


def use_closed_candles_only(session: Session, moment: datetime) -> None:
    """Make every candle read through `session` see only candles that had
    closed by `moment`.

    The collector stores the candle still forming (Twelve Data returns it),
    so without this a signal decided at minute 3 can treat a 3-minute-old
    candle as its newest completed one - seen on production 11 times
    between 2026-09-10 and 2026-09-17, and on every run before ADR-166
    moved H1 collection off minute 44. Signal generation and confirmation
    decide on completed candles only; collection, monitoring and charts do
    not set this and still see the forming candle.
    """
    session.info[_CLOSED_BY_KEY] = moment


class PriceCandleRepository(BaseRepository[PriceCandle]):
    model = PriceCandle

    def _closed_only(
        self, query: Select[tuple[PriceCandle]], timeframe: Timeframe
    ) -> Select[tuple[PriceCandle]]:
        moment = self.session.info.get(_CLOSED_BY_KEY)
        if moment is None:
            return query
        return query.where(PriceCandle.timestamp <= moment - TIMEFRAME_DURATIONS[timeframe])

    def get_by_asset_timeframe_timestamp(
        self, asset_id: uuid.UUID, timeframe: Timeframe, timestamp: datetime
    ) -> PriceCandle | None:
        query = self._filter_by(
            self._query(), asset_id=asset_id, timeframe=timeframe, timestamp=timestamp
        )
        return self.session.execute(query).scalar_one_or_none()

    def get_latest(self, asset_id: uuid.UUID, timeframe: Timeframe) -> PriceCandle | None:
        query = (
            self._closed_only(
                self._filter_by(self._query(), asset_id=asset_id, timeframe=timeframe), timeframe
            )
            .order_by(PriceCandle.timestamp.desc())
            .limit(1)
        )
        return self.session.execute(query).scalar_one_or_none()

    def list_recent(
        self, asset_id: uuid.UUID, timeframe: Timeframe, *, limit: int = 500
    ) -> Sequence[PriceCandle]:
        """The most recent `limit` candles, returned oldest-first (the
        order every indicator function expects)."""
        query = (
            self._closed_only(
                self._filter_by(self._query(), asset_id=asset_id, timeframe=timeframe), timeframe
            )
            .order_by(PriceCandle.timestamp.desc())
            .limit(limit)
        )
        rows = self.session.execute(query).scalars().all()
        return list(reversed(rows))

    def list_range(
        self,
        asset_id: uuid.UUID,
        timeframe: Timeframe,
        *,
        start: datetime,
        end: datetime,
        limit: int | None = None,
    ) -> Sequence[PriceCandle]:
        """Candles in `[start, end]`, oldest-first. When `limit` truncates
        the range, the most recent candles within the range are kept
        (matching `list_recent`'s "most recent N" semantics) rather than
        the oldest."""
        query = select(PriceCandle).where(
            PriceCandle.asset_id == asset_id,
            PriceCandle.timeframe == timeframe,
            PriceCandle.timestamp >= start,
            PriceCandle.timestamp <= end,
        )
        query = self._closed_only(query, timeframe)
        if limit is None:
            return self.session.execute(query.order_by(PriceCandle.timestamp.asc())).scalars().all()

        query = query.order_by(PriceCandle.timestamp.desc()).limit(limit)
        rows = self.session.execute(query).scalars().all()
        return list(reversed(rows))

    def upsert(self, candle: PriceCandle) -> PriceCandle:
        """Insert a candle, or update it in place if one already exists for
        (asset_id, timeframe, timestamp) - see ADR-024.

        Implemented as an explicit get-then-write rather than a dialect-
        specific `ON CONFLICT` clause, so this repository behaves
        identically on SQLite (tests/verification) and Postgres
        (production) without dialect-specific branching.
        """
        existing = self.get_by_asset_timeframe_timestamp(
            candle.asset_id, candle.timeframe, candle.timestamp
        )
        if existing is None:
            self.session.add(candle)
            self.session.flush()
            return candle

        existing.open = candle.open
        existing.high = candle.high
        existing.low = candle.low
        existing.close = candle.close
        existing.volume = candle.volume
        self.session.flush()
        return existing
