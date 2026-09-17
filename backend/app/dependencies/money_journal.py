from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.repositories.money_journal_repository import MoneyJournalRepository
from app.services.money_journal_service import MoneyJournalService


def get_money_journal_repository(db: Annotated[Session, Depends(get_db)]) -> MoneyJournalRepository:
    return MoneyJournalRepository(db)


def get_money_journal_service(
    repository: Annotated[MoneyJournalRepository, Depends(get_money_journal_repository)],
) -> MoneyJournalService:
    return MoneyJournalService(repository=repository)
