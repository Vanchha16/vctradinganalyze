import uuid
from collections.abc import Sequence
from datetime import date, timedelta
from decimal import Decimal

from app.exceptions import ConflictException, ResourceNotFoundException
from app.models.money_entry import MoneyDayEntry, MoneyTradeEntry
from app.repositories.money_journal_repository import MoneyJournalRepository
from app.schemas.money_journal import (
    MoneyDayResponse,
    MoneyDayUpsertRequest,
    MoneyJournalResponse,
    MoneyJournalTotals,
    MoneyTradeResponse,
    MoneyTradeUpsertRequest,
)

_ZERO = Decimal("0")

#: `GET /money/journal` with no range asked for (docs/04, ADR-175). Long
#: enough to show a quarter's shape, short enough that the read-time walk
#: stays a handful of rows.
DEFAULT_RANGE_DAYS = 90


class MoneyJournalService:
    """Business rules for the money journal (ADR-175, docs/03 §15A).

    Mirrors `WatchlistService`'s shape: constructor-injected repository,
    one public method per use case, a private `_resolve_owned_*` guard.
    Every operation is scoped to the calling user - a row that exists but
    belongs to someone else is treated identically to one that does not
    exist, so ownership can never be probed from outside.

    All balances are computed here, at read time, and none are stored
    (ADR-175). Editing a trade from three weeks ago therefore corrects
    every balance after it, which is the correct behaviour for a ledger.
    """

    def __init__(self, repository: MoneyJournalRepository) -> None:
        self._repository = repository

    # --- Reading ---------------------------------------------------------

    def build_journal(
        self, user_id: uuid.UUID, start_date: date | None, end_date: date | None
    ) -> MoneyJournalResponse:
        end = end_date or date.today()
        start = start_date or end - timedelta(days=DEFAULT_RANGE_DAYS)
        if start > end:
            start, end = end, start

        running, anchored = self._carry_forward_to(user_id, start)
        range_opening = running

        days = self._repository.list_days(user_id, start, end)
        trades = self._repository.list_trades(user_id, start, end)
        trades_by_date: dict[date, list[MoneyTradeEntry]] = {}
        for trade in trades:
            trades_by_date.setdefault(trade.trade_date, []).append(trade)

        # An anchor *inside* the range counts too: the carry-forward
        # lookup only sees anchors at or before `start`, so without this a
        # first-ever entry - whose opening balance is by definition inside
        # the window - would be reported as unanchored and its balance
        # labelled a running total.
        anchored = anchored or any(day.opening_balance is not None for day in days)

        days_by_date = {day.entry_date: day for day in days}
        # A date with trades but no day row still gets a row in the
        # response (with `id: null`) - the trade happened, and hiding it
        # would make the totals disagree with the visible days.
        all_dates = sorted(set(days_by_date) | set(trades_by_date))

        rows: list[MoneyDayResponse] = []
        for day_date in all_dates:
            day = days_by_date.get(day_date)
            day_trades = trades_by_date.get(day_date, [])

            # An `opening_balance` re-anchors the walk: it is the
            # operator stating what the account held at the start of that
            # day, which outranks anything accumulated to get there.
            if day is not None and day.opening_balance is not None:
                running = day.opening_balance

            trades_pl = sum((trade.profit_loss for trade in day_trades), _ZERO)
            deposit = day.deposit if day is not None else _ZERO
            withdrawal = day.withdrawal if day is not None else _ZERO
            net_change = deposit - withdrawal + trades_pl
            running = running + net_change

            closing = day.closing_balance if day is not None else None
            rows.append(
                MoneyDayResponse(
                    id=day.id if day is not None else None,
                    entry_date=day_date,
                    opening_balance=day.opening_balance if day is not None else None,
                    deposit=deposit,
                    withdrawal=withdrawal,
                    closing_balance=closing,
                    note=day.note if day is not None else None,
                    trades=[MoneyTradeResponse.model_validate(t) for t in day_trades],
                    trades_pl=trades_pl,
                    net_change=net_change,
                    balance=running,
                    variance=(closing - running) if closing is not None else None,
                )
            )

        return MoneyJournalResponse(
            start_date=start,
            end_date=end,
            anchored=anchored,
            opening_balance=range_opening,
            closing_balance=running,
            days=rows,
            totals=self._totals(days, trades),
        )

    def _carry_forward_to(self, user_id: uuid.UUID, start: date) -> tuple[Decimal, bool]:
        """The running balance as it stands the moment `start` begins.

        Walks from the most recent `opening_balance` anchor at or before
        `start`. With no anchor the walk starts at zero and the caller is
        told `anchored=False`, so a running *total* is never presented as
        an account balance (ADR-175).
        """
        anchor = self._repository.latest_anchor_on_or_before(user_id, start)
        if anchor is None or anchor.opening_balance is None:
            return _ZERO, False

        running = anchor.opening_balance
        if anchor.entry_date >= start:
            return running, True

        # No day between the anchor and `start` can carry an
        # `opening_balance` of its own - the anchor is by definition the
        # latest one - so this window needs no re-anchoring check.
        window_end = start - timedelta(days=1)
        for day in self._repository.list_days(user_id, anchor.entry_date, window_end):
            running = running + day.deposit - day.withdrawal
        for trade in self._repository.list_trades(user_id, anchor.entry_date, window_end):
            running = running + trade.profit_loss
        return running, True

    @staticmethod
    def _totals(
        days: Sequence[MoneyDayEntry], trades: Sequence[MoneyTradeEntry]
    ) -> MoneyJournalTotals:
        results = [trade.profit_loss for trade in trades]
        return MoneyJournalTotals(
            days_recorded=len(days),
            trades_recorded=len(trades),
            deposits=sum((day.deposit for day in days), _ZERO),
            withdrawals=sum((day.withdrawal for day in days), _ZERO),
            trades_pl=sum(results, _ZERO),
            # A break-even trade counts as neither, so the two never sum
            # to more than `trades_recorded`.
            wins=sum(1 for pl in results if pl > 0),
            losses=sum(1 for pl in results if pl < 0),
            best_trade=max(results) if results else None,
            worst_trade=min(results) if results else None,
        )

    # --- Day entries -----------------------------------------------------

    def create_day(self, user_id: uuid.UUID, body: MoneyDayUpsertRequest) -> MoneyDayEntry:
        if self._repository.get_day_by_date(user_id, body.entry_date) is not None:
            raise ConflictException(f"{body.entry_date.isoformat()} is already recorded.")

        entry = MoneyDayEntry(user_id=user_id, **body.model_dump())
        self._repository.create_day(entry)
        self._repository.commit()
        return entry

    def update_day(
        self, user_id: uuid.UUID, entry_id: uuid.UUID, body: MoneyDayUpsertRequest
    ) -> MoneyDayEntry:
        entry = self._resolve_owned_day(user_id, entry_id)

        existing = self._repository.get_day_by_date(user_id, body.entry_date)
        if existing is not None and existing.id != entry.id:
            raise ConflictException(f"{body.entry_date.isoformat()} is already recorded.")

        for field, value in body.model_dump().items():
            setattr(entry, field, value)
        self._repository.commit()
        return entry

    def delete_day(self, user_id: uuid.UUID, entry_id: uuid.UUID) -> None:
        """Deletes the day's note and cash movements only - that date's
        trades are separate rows and survive (ADR-175)."""
        entry = self._resolve_owned_day(user_id, entry_id)
        self._repository.delete_day(entry)
        self._repository.commit()

    # --- Trade entries ---------------------------------------------------

    def create_trade(self, user_id: uuid.UUID, body: MoneyTradeUpsertRequest) -> MoneyTradeEntry:
        trade = MoneyTradeEntry(user_id=user_id, **body.model_dump())
        self._repository.create_trade(trade)
        self._repository.commit()
        return trade

    def update_trade(
        self, user_id: uuid.UUID, trade_id: uuid.UUID, body: MoneyTradeUpsertRequest
    ) -> MoneyTradeEntry:
        trade = self._resolve_owned_trade(user_id, trade_id)
        for field, value in body.model_dump().items():
            setattr(trade, field, value)
        self._repository.commit()
        return trade

    def delete_trade(self, user_id: uuid.UUID, trade_id: uuid.UUID) -> None:
        trade = self._resolve_owned_trade(user_id, trade_id)
        self._repository.delete_trade(trade)
        self._repository.commit()

    # --- Ownership -------------------------------------------------------

    def _resolve_owned_day(self, user_id: uuid.UUID, entry_id: uuid.UUID) -> MoneyDayEntry:
        entry = self._repository.get_day(entry_id)
        if entry is None or entry.user_id != user_id:
            raise ResourceNotFoundException(f"Unknown money journal day: {entry_id}")
        return entry

    def _resolve_owned_trade(self, user_id: uuid.UUID, trade_id: uuid.UUID) -> MoneyTradeEntry:
        trade = self._repository.get_trade(trade_id)
        if trade is None or trade.user_id != user_id:
            raise ResourceNotFoundException(f"Unknown money journal trade: {trade_id}")
        return trade
