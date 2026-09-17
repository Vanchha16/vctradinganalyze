import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Numeric, String, UniqueConstraint, Uuid, text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base
from app.database.mixins import TimestampMixin, UUIDMixin

#: Account currency, not a quote - two decimals, unlike the
#: `Numeric(20, 8)` prices and lot sizes use elsewhere (ADR-175).
_MONEY = Numeric(20, 2)


class MoneyDayEntry(Base, UUIDMixin, TimestampMixin):
    """One calendar day of the operator's own money record (ADR-175,
    docs/03 §15A).

    Hand-entered and owned by exactly one user: no engine, ingestion job
    or AI call ever writes here. At most one row per (user, date) - "note
    my money every single day" means literally one row per day, and a
    second row for the same date is a conflict, not a duplicate.

    Balances are *not* stored. `opening_balance` is an anchor a read-time
    walk starts from, and `closing_balance` is the operator's own figure
    from their broker terminal - deliberately never derived, so the two
    can be compared and a missed entry becomes visible.
    """

    __tablename__ = "money_day_entries"
    __table_args__ = (
        UniqueConstraint("user_id", "entry_date", name="uq_money_day_entries_user_date"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    entry_date: Mapped[date] = mapped_column(Date, nullable=False)
    opening_balance: Mapped[Decimal | None] = mapped_column(_MONEY, nullable=True)
    deposit: Mapped[Decimal] = mapped_column(_MONEY, nullable=False, server_default=text("0"))
    withdrawal: Mapped[Decimal] = mapped_column(_MONEY, nullable=False, server_default=text("0"))
    closing_balance: Mapped[Decimal | None] = mapped_column(_MONEY, nullable=True)
    note: Mapped[str | None] = mapped_column(String(500), nullable=True)


class MoneyTradeEntry(Base, UUIDMixin, TimestampMixin):
    """One hand-logged trade (ADR-175, docs/03 §15A).

    Carries its own `trade_date` and has deliberately no foreign key to
    `MoneyDayEntry`: a trade can be logged for a date with no day row
    yet, and deleting a day row must never delete trade history. The two
    are joined at read time on (user_id, date).

    `profit_loss` is the realised result in account currency, negative
    for a loss. It is what the operator says it is - this table records
    trades the platform never saw, including ones taken by hand on a
    phone.
    """

    __tablename__ = "money_trade_entries"

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    trade_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    symbol: Mapped[str] = mapped_column(String(32), nullable=False)
    direction: Mapped[str] = mapped_column(String(8), nullable=False)
    lot_size: Mapped[Decimal | None] = mapped_column(Numeric(20, 8), nullable=True)
    risk_amount: Mapped[Decimal | None] = mapped_column(_MONEY, nullable=True)
    profit_loss: Mapped[Decimal] = mapped_column(_MONEY, nullable=False)
    note: Mapped[str | None] = mapped_column(String(500), nullable=True)
