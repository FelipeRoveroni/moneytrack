"""Cria as estruturas de recorrências.

Revision ID: 20260826_02
Revises: 20260825_01
Create Date: 2026-08-26
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20260826_02"
down_revision: str | None = "20260825_01"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "recurrence_rules",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("description", sa.String(length=160), nullable=False),
        sa.Column("amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column(
            "type",
            sa.Enum(
                "income",
                "expense",
                name="recurrence_transaction_type",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
        ),
        sa.Column(
            "frequency",
            sa.Enum(
                "daily",
                "weekly",
                "monthly",
                name="recurrence_frequency",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
        ),
        sa.Column("interval", sa.SmallInteger(), server_default="1", nullable=False),
        sa.Column(
            "occurrences_per_period",
            sa.SmallInteger(),
            server_default="1",
            nullable=False,
        ),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("category_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("amount > 0", name="ck_recurrence_rules_amount_positive"),
        sa.CheckConstraint("interval >= 1", name="ck_recurrence_rules_interval_positive"),
        sa.CheckConstraint(
            "occurrences_per_period >= 1",
            name="ck_recurrence_rules_occurrences_positive",
        ),
        sa.CheckConstraint(
            "end_date IS NULL OR end_date >= start_date",
            name="ck_recurrence_rules_date_range",
        ),
        sa.ForeignKeyConstraint(["category_id"], ["categories.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_recurrence_rules_id", "recurrence_rules", ["id"])
    op.create_index("ix_recurrence_rules_start_date", "recurrence_rules", ["start_date"])
    op.create_index("ix_recurrence_rules_is_active", "recurrence_rules", ["is_active"])

    op.create_table(
        "recurrence_schedules",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("recurrence_id", sa.Integer(), nullable=False),
        sa.Column("weekday", sa.SmallInteger(), nullable=True),
        sa.Column("day_of_month", sa.SmallInteger(), nullable=True),
        sa.Column("occurrences_count", sa.SmallInteger(), server_default="1", nullable=False),
        sa.CheckConstraint(
            "(weekday IS NOT NULL AND day_of_month IS NULL) OR "
            "(weekday IS NULL AND day_of_month IS NOT NULL)",
            name="ck_recurrence_schedules_day_type",
        ),
        sa.CheckConstraint(
            "weekday IS NULL OR weekday BETWEEN 0 AND 6",
            name="ck_recurrence_schedules_weekday",
        ),
        sa.CheckConstraint(
            "day_of_month IS NULL OR day_of_month BETWEEN 1 AND 31",
            name="ck_recurrence_schedules_day_of_month",
        ),
        sa.CheckConstraint(
            "occurrences_count >= 1",
            name="ck_recurrence_schedules_occurrences_positive",
        ),
        sa.ForeignKeyConstraint(
            ["recurrence_id"],
            ["recurrence_rules.id"],
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint(
            "recurrence_id",
            "weekday",
            name="uq_recurrence_schedule_weekday",
        ),
        sa.UniqueConstraint(
            "recurrence_id",
            "day_of_month",
            name="uq_recurrence_schedule_day_of_month",
        ),
    )
    op.create_index("ix_recurrence_schedules_id", "recurrence_schedules", ["id"])
    op.create_index(
        "ix_recurrence_schedules_recurrence_id",
        "recurrence_schedules",
        ["recurrence_id"],
    )

    op.create_table(
        "recurrence_exceptions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("recurrence_id", sa.Integer(), nullable=False),
        sa.Column("exception_date", sa.Date(), nullable=False),
        sa.Column("occurrences_count", sa.SmallInteger(), server_default="0", nullable=False),
        sa.Column("amount_override", sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column("reason", sa.String(length=160), nullable=True),
        sa.CheckConstraint(
            "occurrences_count >= 0",
            name="ck_recurrence_exceptions_occurrences_non_negative",
        ),
        sa.CheckConstraint(
            "amount_override IS NULL OR amount_override > 0",
            name="ck_recurrence_exceptions_amount_positive",
        ),
        sa.ForeignKeyConstraint(
            ["recurrence_id"],
            ["recurrence_rules.id"],
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint(
            "recurrence_id",
            "exception_date",
            name="uq_recurrence_exception_date",
        ),
    )
    op.create_index("ix_recurrence_exceptions_id", "recurrence_exceptions", ["id"])
    op.create_index(
        "ix_recurrence_exceptions_recurrence_id",
        "recurrence_exceptions",
        ["recurrence_id"],
    )
    op.create_index(
        "ix_recurrence_exceptions_exception_date",
        "recurrence_exceptions",
        ["exception_date"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_recurrence_exceptions_exception_date",
        table_name="recurrence_exceptions",
    )
    op.drop_index(
        "ix_recurrence_exceptions_recurrence_id",
        table_name="recurrence_exceptions",
    )
    op.drop_index("ix_recurrence_exceptions_id", table_name="recurrence_exceptions")
    op.drop_table("recurrence_exceptions")

    op.drop_index(
        "ix_recurrence_schedules_recurrence_id",
        table_name="recurrence_schedules",
    )
    op.drop_index("ix_recurrence_schedules_id", table_name="recurrence_schedules")
    op.drop_table("recurrence_schedules")

    op.drop_index("ix_recurrence_rules_is_active", table_name="recurrence_rules")
    op.drop_index("ix_recurrence_rules_start_date", table_name="recurrence_rules")
    op.drop_index("ix_recurrence_rules_id", table_name="recurrence_rules")
    op.drop_table("recurrence_rules")

