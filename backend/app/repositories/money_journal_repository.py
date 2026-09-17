import uuid
from collections.abc import Sequence
from datetime import date

from sqlalchemy import select

from app.models.money_entry import MoneyDayEntry, MoneyTradeEntry
from app.repositories.base import BaseRepository


class MoneyJournalRepository(BaseRepository[MoneyDayEntry]):
    """Persistence for both money journal tables (ADR-175).

    One repository for two tables, following `WatchlistRepository`'s
    precedent: every read that wants days wants that range's trades in
    the same breath, since the rollup is computed by joining them at
    read time. They are separate tables, not parent and child, so each
    gets its own full set of operations.
    """

    model = MoneyDayEntry

    # --- Day entries -----------------------------------------------------

    def create_day(self, entry: MoneyDayEntry) -> MoneyDayEntry:
        self.session.add(entry)
        self.session.flush()
        return entry

    def get_day(self, entry_id: uuid.UUID) -> MoneyDayEntry | None:
        return self.session.get(MoneyDayEntry, entry_id)

    def get_day_by_date(self, user_id: uuid.UUID, entry_date: date) -> MoneyDayEntry | None:
        query = self._query().filter_by(user_id=user_id, entry_date=entry_date)
        return self.session.execute(query).scalar_one_or_none()

    def list_days(
        self, user_id: uuid.UUID, start_date: date, end_date: date
    ) -> Sequence[MoneyDayEntry]:
        query = (
            self._query()
            .where(
                MoneyDayEntry.user_id == user_id,
                MoneyDayEntry.entry_date >= start_date,
                MoneyDayEntry.entry_date <= end_date,
            )
            .order_by(MoneyDayEntry.entry_date.asc())
        )
        return self.session.execute(query).scalars().all()

    def delete_day(self, entry: MoneyDayEntry) -> None:
        self.session.delete(entry)
        self.session.flush()

    # --- Balance anchoring -----------------------------------------------

    def latest_anchor_on_or_before(
        self, user_id: uuid.UUID, on_or_before: date
    ) -> MoneyDayEntry | None:
        """The most recent day at or before `on_or_before` that sets an
        `opening_balance` - the point a read-time running balance walks
        forward from (ADR-175).

        Returns None when the user has never recorded one before that
        date, which the response reports as `anchored: false` rather than
        presenting zero as if it were an account balance.
        """
        query = (
            self._query()
            .where(
                MoneyDayEntry.user_id == user_id,
                MoneyDayEntry.entry_date <= on_or_before,
                MoneyDayEntry.opening_balance.is_not(None),
            )
            .order_by(MoneyDayEntry.entry_date.desc())
            .limit(1)
        )
        return self.session.execute(query).scalars().first()

    # --- Trade entries ---------------------------------------------------

    def create_trade(self, trade: MoneyTradeEntry) -> MoneyTradeEntry:
        self.session.add(trade)
        self.session.flush()
        return trade

    def get_trade(self, trade_id: uuid.UUID) -> MoneyTradeEntry | None:
        return self.session.get(MoneyTradeEntry, trade_id)

    def list_trades(
        self, user_id: uuid.UUID, start_date: date, end_date: date
    ) -> Sequence[MoneyTradeEntry]:
        query = (
            select(MoneyTradeEntry)
            .where(
                MoneyTradeEntry.user_id == user_id,
                MoneyTradeEntry.trade_date >= start_date,
                MoneyTradeEntry.trade_date <= end_date,
            )
            .order_by(MoneyTradeEntry.trade_date.asc(), MoneyTradeEntry.created_at.asc())
        )
        return self.session.execute(query).scalars().all()

    def delete_trade(self, trade: MoneyTradeEntry) -> None:
        self.session.delete(trade)
        self.session.flush()
