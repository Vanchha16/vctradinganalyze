from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.dependencies import get_current_user
from app.dependencies.money_journal import get_money_journal_service
from app.models.user import User
from app.schemas.money_journal import (
    MoneyDayEntryResponse,
    MoneyDayUpsertRequest,
    MoneyJournalResponse,
    MoneyTradeResponse,
    MoneyTradeUpsertRequest,
)
from app.services.money_journal_service import MoneyJournalService

router = APIRouter(tags=["money-journal"])

_Service = Annotated[MoneyJournalService, Depends(get_money_journal_service)]
_CurrentUser = Annotated[User, Depends(get_current_user)]


@router.get("/money/journal", response_model=MoneyJournalResponse)
async def get_money_journal(
    current_user: _CurrentUser,
    service: _Service,
    start_date: Annotated[date | None, Query()] = None,
    end_date: Annotated[date | None, Query()] = None,
) -> MoneyJournalResponse:
    """docs/04 "Money Journal", ADR-175 - the caller's own days in a range,
    each with its trades and its read-time rollup. Defaults to the last 90
    days."""
    return service.build_journal(current_user.id, start_date, end_date)


@router.post("/money/days", response_model=MoneyDayEntryResponse, status_code=201)
async def create_money_day(
    body: MoneyDayUpsertRequest,
    current_user: _CurrentUser,
    service: _Service,
) -> MoneyDayEntryResponse:
    """A second row for a date already recorded is a 409, not a duplicate
    (ADR-175). Returns the stored row only - every balance after this
    date may have moved, so the caller refetches the journal."""
    entry = service.create_day(current_user.id, body)
    return MoneyDayEntryResponse.model_validate(entry)


@router.put("/money/days/{entry_id}", response_model=MoneyDayEntryResponse)
async def update_money_day(
    entry_id: UUID,
    body: MoneyDayUpsertRequest,
    current_user: _CurrentUser,
    service: _Service,
) -> MoneyDayEntryResponse:
    entry = service.update_day(current_user.id, entry_id, body)
    return MoneyDayEntryResponse.model_validate(entry)


@router.delete("/money/days/{entry_id}", status_code=204)
async def delete_money_day(
    entry_id: UUID,
    current_user: _CurrentUser,
    service: _Service,
) -> None:
    """Removes the day's note and cash movements. That date's trades are
    separate rows and are left untouched (ADR-175)."""
    service.delete_day(current_user.id, entry_id)


@router.post("/money/trades", response_model=MoneyTradeResponse, status_code=201)
async def create_money_trade(
    body: MoneyTradeUpsertRequest,
    current_user: _CurrentUser,
    service: _Service,
) -> MoneyTradeResponse:
    trade = service.create_trade(current_user.id, body)
    return MoneyTradeResponse.model_validate(trade)


@router.put("/money/trades/{trade_id}", response_model=MoneyTradeResponse)
async def update_money_trade(
    trade_id: UUID,
    body: MoneyTradeUpsertRequest,
    current_user: _CurrentUser,
    service: _Service,
) -> MoneyTradeResponse:
    trade = service.update_trade(current_user.id, trade_id, body)
    return MoneyTradeResponse.model_validate(trade)


@router.delete("/money/trades/{trade_id}", status_code=204)
async def delete_money_trade(
    trade_id: UUID,
    current_user: _CurrentUser,
    service: _Service,
) -> None:
    service.delete_trade(current_user.id, trade_id)
