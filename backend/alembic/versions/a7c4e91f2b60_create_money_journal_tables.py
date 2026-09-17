"""create money_journal tables

Revision ID: a7c4e91f2b60
Revises: b4e7d2a91c35
Create Date: 2026-09-17 09:10:00.000000

ADR-175: the operator's own money-management record - one row per
calendar day, plus the trades that made that day what it was. Written by
hand, like c8a2e5d17f40, so autogenerate's spurious
`uq_telegram_accounts_*` drops cannot creep in.

`deposit`/`withdrawal` carry `server_default=sa.text("0")` to match the
models exactly: without it the column defaults differ between a
migrated database and `Base.metadata.create_all` in the tests, which is
the divergence this project has been bitten by before.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "a7c4e91f2b60"
down_revision: str | Sequence[str] | None = "b4e7d2a91c35"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

#: Account currency, not a quote (ADR-175).
_MONEY = sa.Numeric(precision=20, scale=2)


def upgrade() -> None:
    op.create_table(
        "money_day_entries",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("entry_date", sa.Date(), nullable=False),
        sa.Column("opening_balance", _MONEY, nullable=True),
        sa.Column("deposit", _MONEY, server_default=sa.text("0"), nullable=False),
        sa.Column("withdrawal", _MONEY, server_default=sa.text("0"), nullable=False),
        sa.Column("closing_balance", _MONEY, nullable=True),
        sa.Column("note", sa.String(length=500), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "entry_date", name="uq_money_day_entries_user_date"),
    )
    op.create_index("ix_money_day_entries_user_id", "money_day_entries", ["user_id"])

    op.create_table(
        "money_trade_entries",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("trade_date", sa.Date(), nullable=False),
        sa.Column("symbol", sa.String(length=32), nullable=False),
        sa.Column("direction", sa.String(length=8), nullable=False),
        sa.Column("lot_size", sa.Numeric(precision=20, scale=8), nullable=True),
        sa.Column("risk_amount", _MONEY, nullable=True),
        sa.Column("profit_loss", _MONEY, nullable=False),
        sa.Column("note", sa.String(length=500), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        # No FK to money_day_entries by design (ADR-175): a trade may be
        # logged for a date with no day row, and deleting a day row must
        # never delete trade history.
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_money_trade_entries_user_id", "money_trade_entries", ["user_id"])
    op.create_index("ix_money_trade_entries_trade_date", "money_trade_entries", ["trade_date"])


def downgrade() -> None:
    op.drop_index("ix_money_trade_entries_trade_date", table_name="money_trade_entries")
    op.drop_index("ix_money_trade_entries_user_id", table_name="money_trade_entries")
    op.drop_table("money_trade_entries")
    op.drop_index("ix_money_day_entries_user_id", table_name="money_day_entries")
    op.drop_table("money_day_entries")
