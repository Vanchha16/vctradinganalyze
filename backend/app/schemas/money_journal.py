import uuid
from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

#: Amounts are account currency, two decimals (ADR-175). `ge=0` on
#: deposit/withdrawal keeps the direction in the field name rather than
#: the sign - a negative deposit is a data-entry slip, not a withdrawal.
_Money = Decimal


class MoneyDayUpsertRequest(BaseModel):
    """`POST /money/days` and `PUT /money/days/{id}` (ADR-175)."""

    entry_date: date
    opening_balance: _Money | None = None
    deposit: _Money = Field(default=Decimal("0"), ge=0)
    withdrawal: _Money = Field(default=Decimal("0"), ge=0)
    closing_balance: _Money | None = None
    note: str | None = Field(default=None, max_length=500)


class MoneyTradeUpsertRequest(BaseModel):
    """`POST /money/trades` and `PUT /money/trades/{id}` (ADR-175).

    `profit_loss` is signed - negative is a loss - because that is the
    one number where the sign carries the meaning.
    """

    trade_date: date
    symbol: str = Field(min_length=1, max_length=32)
    direction: Literal["buy", "sell"]
    lot_size: Decimal | None = Field(default=None, ge=0)
    risk_amount: _Money | None = Field(default=None, ge=0)
    profit_loss: _Money
    note: str | None = Field(default=None, max_length=500)


class MoneyTradeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    trade_date: date
    symbol: str
    direction: str
    lot_size: Decimal | None
    risk_amount: _Money | None
    profit_loss: _Money
    note: str | None


class MoneyDayEntryResponse(BaseModel):
    """The stored row on its own, returned by the day mutations. Nothing
    computed: a day's numbers change every balance after it, so the
    caller refetches `GET /money/journal` rather than patching a single
    row into a cached total."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    entry_date: date
    opening_balance: _Money | None
    deposit: _Money
    withdrawal: _Money
    closing_balance: _Money | None
    note: str | None


class MoneyDayResponse(BaseModel):
    """A recorded day plus everything computed from it at read time.

    `balance` is derived (ADR-175); `closing_balance` is what the
    operator's broker actually showed. `variance` is the second minus the
    first, and is null when no `closing_balance` was entered - it is the
    number that makes a forgotten entry visible instead of silent.
    """

    id: uuid.UUID | None
    entry_date: date
    opening_balance: _Money | None
    deposit: _Money
    withdrawal: _Money
    closing_balance: _Money | None
    note: str | None
    trades: list[MoneyTradeResponse]
    trades_pl: _Money
    net_change: _Money
    balance: _Money
    variance: _Money | None


class MoneyJournalTotals(BaseModel):
    days_recorded: int
    trades_recorded: int
    deposits: _Money
    withdrawals: _Money
    trades_pl: _Money
    wins: int
    losses: int
    best_trade: _Money | None
    worst_trade: _Money | None


class MoneyJournalResponse(BaseModel):
    """`GET /money/journal` (ADR-175).

    `anchored` is false when no `opening_balance` exists at or before the
    range - the running balance then starts from zero and is a running
    *total*, not an account balance. The UI must say so rather than
    printing a figure that looks like money in an account.
    """

    start_date: date
    end_date: date
    anchored: bool
    opening_balance: _Money
    closing_balance: _Money
    days: list[MoneyDayResponse]
    totals: MoneyJournalTotals
