"""Route tests for the money journal (ADR-175).

Mirrors `test_watchlist_routes.py`'s in-memory SQLite +
`dependency_overrides` pattern, including its `_as()` note:
`FastAPI.dependency_overrides` is a single dict on the shared `app`
object, so a test needing two identities flips the override immediately
before each call rather than holding two `TestClient`s.

The arithmetic tests are the point of this file. Balances are computed at
read time (ADR-175), so a wrong walk is silent - it produces a plausible
number, not an error.
"""

import uuid
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.dependencies import get_current_user, get_db
from app.main import app
from app.models.enums import UserRole
from app.models.money_entry import MoneyDayEntry, MoneyTradeEntry
from app.models.user import User

_TABLES = [User.__table__, MoneyDayEntry.__table__, MoneyTradeEntry.__table__]

_USER_A = User(
    id=uuid.uuid4(),
    email="money-a@example.com",
    username="money-a",
    password_hash="hashed",
    role=UserRole.REGISTERED,
)
_USER_B = User(
    id=uuid.uuid4(),
    email="money-b@example.com",
    username="money-b",
    password_hash="hashed",
    role=UserRole.REGISTERED,
)


def _as(user: User) -> None:
    app.dependency_overrides[get_current_user] = lambda: user


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine, tables=_TABLES)

    def override_get_db() -> Generator[Session, None, None]:
        db = Session(engine)
        try:
            yield db
        finally:
            db.close()

    with Session(engine) as seed:
        seed.add_all(
            [
                User(
                    id=u.id,
                    email=u.email,
                    username=u.username,
                    password_hash=u.password_hash,
                    role=u.role,
                )
                for u in (_USER_A, _USER_B)
            ]
        )
        seed.commit()

    app.dependency_overrides[get_db] = override_get_db
    _as(_USER_A)
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine, tables=_TABLES)
        engine.dispose()


def _day(client: TestClient, **body: object) -> dict:
    response = client.post("/api/v1/money/days", json=body)
    assert response.status_code == 201, response.text
    return response.json()


def _trade(client: TestClient, **body: object) -> dict:
    payload = {"symbol": "XAUUSD", "direction": "buy", **body}
    response = client.post("/api/v1/money/trades", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def _journal(client: TestClient, **params: object) -> dict:
    response = client.get("/api/v1/money/journal", params=params)
    assert response.status_code == 200, response.text
    return response.json()


# --- The read-time walk ---------------------------------------------------


def test_running_balance_walks_forward_from_the_opening_balance(client: TestClient) -> None:
    _day(client, entry_date="2026-09-01", opening_balance="1000.00")
    _trade(client, trade_date="2026-09-01", profit_loss="150.00")
    _day(client, entry_date="2026-09-02", deposit="500.00")
    _trade(client, trade_date="2026-09-02", profit_loss="-75.50")

    body = _journal(client, start_date="2026-09-01", end_date="2026-09-30")

    assert body["anchored"] is True
    assert body["opening_balance"] == "1000.00"
    day_one, day_two = body["days"]
    assert day_one["trades_pl"] == "150.00"
    assert day_one["balance"] == "1150.00"
    # 1150 + 500 deposit - 75.50 loss
    assert day_two["net_change"] == "424.50"
    assert day_two["balance"] == "1574.50"
    assert body["closing_balance"] == "1574.50"


def test_unanchored_journal_reports_a_running_total_not_a_balance(client: TestClient) -> None:
    """With no `opening_balance` anywhere, the walk starts at zero and
    says so - the UI must not print that as money in an account."""
    _trade(client, trade_date="2026-09-03", profit_loss="40.00")

    body = _journal(client, start_date="2026-09-01", end_date="2026-09-30")

    assert body["anchored"] is False
    assert body["opening_balance"] == "0"
    assert body["days"][0]["balance"] == "40.00"


def test_anchor_before_the_range_is_carried_forward(client: TestClient) -> None:
    _day(client, entry_date="2026-08-01", opening_balance="2000.00", deposit="100.00")
    _trade(client, trade_date="2026-08-15", profit_loss="-200.00")
    _trade(client, trade_date="2026-09-05", profit_loss="50.00")

    body = _journal(client, start_date="2026-09-01", end_date="2026-09-30")

    # 2000 + 100 - 200, all of it outside the requested range.
    assert body["anchored"] is True
    assert body["opening_balance"] == "1900.00"
    assert body["days"][0]["balance"] == "1950.00"


def test_a_later_opening_balance_re_anchors_the_walk(client: TestClient) -> None:
    """Stating what the account held that morning outranks whatever the
    walk accumulated to get there - that is how a drifted book is
    corrected without editing history."""
    _day(client, entry_date="2026-09-01", opening_balance="1000.00")
    _trade(client, trade_date="2026-09-01", profit_loss="500.00")
    _day(client, entry_date="2026-09-02", opening_balance="800.00")

    body = _journal(client, start_date="2026-09-01", end_date="2026-09-30")

    assert body["days"][0]["balance"] == "1500.00"
    assert body["days"][1]["balance"] == "800.00"


def test_variance_exposes_a_book_that_disagrees_with_the_broker(client: TestClient) -> None:
    _day(client, entry_date="2026-09-01", opening_balance="1000.00", closing_balance="1120.00")
    _trade(client, trade_date="2026-09-01", profit_loss="100.00")

    day = _journal(client, start_date="2026-09-01", end_date="2026-09-01")["days"][0]

    assert day["balance"] == "1100.00"
    # The broker says 1120: a 20.00 movement that never got written down.
    assert day["variance"] == "20.00"


def test_variance_is_null_when_no_closing_balance_was_entered(client: TestClient) -> None:
    _day(client, entry_date="2026-09-01", opening_balance="1000.00")

    assert (
        _journal(client, start_date="2026-09-01", end_date="2026-09-01")["days"][0]["variance"]
        is None
    )


def test_a_trade_on_a_date_with_no_day_row_still_appears(client: TestClient) -> None:
    _trade(client, trade_date="2026-09-07", profit_loss="25.00")

    day = _journal(client, start_date="2026-09-01", end_date="2026-09-30")["days"][0]

    assert day["id"] is None
    assert day["entry_date"] == "2026-09-07"
    assert day["trades_pl"] == "25.00"


def test_totals_count_wins_losses_and_extremes(client: TestClient) -> None:
    _day(client, entry_date="2026-09-01", deposit="100.00", withdrawal="30.00")
    _trade(client, trade_date="2026-09-01", profit_loss="80.00")
    _trade(client, trade_date="2026-09-02", profit_loss="-20.00")
    # A break-even trade is neither a win nor a loss.
    _trade(client, trade_date="2026-09-03", profit_loss="0.00")

    totals = _journal(client, start_date="2026-09-01", end_date="2026-09-30")["totals"]

    assert totals["days_recorded"] == 1
    assert totals["trades_recorded"] == 3
    assert totals["deposits"] == "100.00"
    assert totals["withdrawals"] == "30.00"
    assert totals["trades_pl"] == "60.00"
    assert (totals["wins"], totals["losses"]) == (1, 1)
    assert totals["best_trade"] == "80.00"
    assert totals["worst_trade"] == "-20.00"


def test_range_defaults_to_the_last_90_days(client: TestClient) -> None:
    body = _journal(client)

    assert (
        __import__("datetime").date.fromisoformat(body["end_date"])
        - __import__("datetime").date.fromisoformat(body["start_date"])
    ).days == 90


# --- Writing --------------------------------------------------------------


def test_a_second_entry_for_the_same_date_is_a_conflict(client: TestClient) -> None:
    _day(client, entry_date="2026-09-01", deposit="10.00")

    response = client.post("/api/v1/money/days", json={"entry_date": "2026-09-01"})

    assert response.status_code == 409


def test_moving_a_day_onto_an_already_recorded_date_is_a_conflict(client: TestClient) -> None:
    first = _day(client, entry_date="2026-09-01")
    _day(client, entry_date="2026-09-02")

    response = client.put(f"/api/v1/money/days/{first['id']}", json={"entry_date": "2026-09-02"})

    assert response.status_code == 409


def test_editing_an_old_trade_corrects_every_balance_after_it(client: TestClient) -> None:
    """The ledger property ADR-175 chose read-time computation for."""
    _day(client, entry_date="2026-09-01", opening_balance="1000.00")
    trade = _trade(client, trade_date="2026-09-01", profit_loss="100.00")
    _trade(client, trade_date="2026-09-10", profit_loss="50.00")

    assert _journal(client)["closing_balance"] == "1150.00"

    response = client.put(
        f"/api/v1/money/trades/{trade['id']}",
        json={
            "trade_date": "2026-09-01",
            "symbol": "XAUUSD",
            "direction": "buy",
            "profit_loss": "-100.00",
        },
    )
    assert response.status_code == 200

    assert _journal(client)["closing_balance"] == "950.00"


def test_deleting_a_day_leaves_that_dates_trades_intact(client: TestClient) -> None:
    day = _day(client, entry_date="2026-09-01", deposit="500.00")
    _trade(client, trade_date="2026-09-01", profit_loss="70.00")

    assert client.delete(f"/api/v1/money/days/{day['id']}").status_code == 204

    body = _journal(client, start_date="2026-09-01", end_date="2026-09-30")
    assert body["totals"]["trades_recorded"] == 1
    assert body["days"][0]["id"] is None
    assert body["days"][0]["trades_pl"] == "70.00"
    assert body["days"][0]["deposit"] == "0"


def test_deposit_may_not_be_negative(client: TestClient) -> None:
    response = client.post(
        "/api/v1/money/days", json={"entry_date": "2026-09-01", "deposit": "-5.00"}
    )

    assert response.status_code == 422


# --- Ownership ------------------------------------------------------------


def test_another_users_journal_is_invisible(client: TestClient) -> None:
    _day(client, entry_date="2026-09-01", opening_balance="1000.00")
    _trade(client, trade_date="2026-09-01", profit_loss="100.00")

    _as(_USER_B)
    body = _journal(client, start_date="2026-09-01", end_date="2026-09-30")

    assert body["days"] == []
    assert body["anchored"] is False
    assert body["totals"]["trades_recorded"] == 0


def test_another_users_rows_cannot_be_edited_or_deleted(client: TestClient) -> None:
    """404, not 403: ownership must not be probeable from outside."""
    day = _day(client, entry_date="2026-09-01")
    trade = _trade(client, trade_date="2026-09-01", profit_loss="10.00")

    _as(_USER_B)
    assert client.delete(f"/api/v1/money/days/{day['id']}").status_code == 404
    assert client.delete(f"/api/v1/money/trades/{trade['id']}").status_code == 404
    assert (
        client.put(f"/api/v1/money/days/{day['id']}", json={"entry_date": "2026-09-05"}).status_code
        == 404
    )


def test_an_opening_balance_inside_the_range_still_counts_as_anchored(
    client: TestClient,
) -> None:
    """Caught in local testing: the carry-forward lookup only sees anchors
    at or before the range start, so a first-ever entry - whose opening
    balance is necessarily *inside* the default window - was reported as
    unanchored, and the UI labelled a real $1,000 balance a running
    total."""
    _day(client, entry_date="2026-09-15", opening_balance="1000.00")

    body = _journal(client)

    assert body["anchored"] is True
    assert body["days"][0]["balance"] == "1000.00"
