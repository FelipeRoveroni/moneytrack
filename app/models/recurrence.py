from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    SmallInteger,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.transaction import TransactionType


class RecurrenceFrequency(StrEnum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"


class RecurrenceRule(Base):
    __tablename__ = "recurrence_rules"
    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_recurrence_rules_amount_positive"),
        CheckConstraint("interval >= 1", name="ck_recurrence_rules_interval_positive"),
        CheckConstraint(
            "occurrences_per_period >= 1",
            name="ck_recurrence_rules_occurrences_positive",
        ),
        CheckConstraint(
            "end_date IS NULL OR end_date >= start_date",
            name="ck_recurrence_rules_date_range",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    description: Mapped[str] = mapped_column(String(160))
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    type: Mapped[TransactionType] = mapped_column(
        SqlEnum(
            TransactionType,
            name="recurrence_transaction_type",
            native_enum=False,
            create_constraint=True,
            validate_strings=True,
            values_callable=lambda enum: [item.value for item in enum],
        )
    )
    frequency: Mapped[RecurrenceFrequency] = mapped_column(
        SqlEnum(
            RecurrenceFrequency,
            name="recurrence_frequency",
            native_enum=False,
            create_constraint=True,
            validate_strings=True,
            values_callable=lambda enum: [item.value for item in enum],
        )
    )
    interval: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1")
    occurrences_per_period: Mapped[int] = mapped_column(
        SmallInteger,
        default=1,
        server_default="1",
    )
    start_date: Mapped[date] = mapped_column(Date, index=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1", index=True)
    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
    )

    category: Mapped["Category | None"] = relationship(  # noqa: F821
        back_populates="recurrence_rules"
    )
    schedules: Mapped[list["RecurrenceSchedule"]] = relationship(
        back_populates="recurrence",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    exceptions: Mapped[list["RecurrenceException"]] = relationship(
        back_populates="recurrence",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class RecurrenceSchedule(Base):
    __tablename__ = "recurrence_schedules"
    __table_args__ = (
        CheckConstraint(
            "(weekday IS NOT NULL AND day_of_month IS NULL) OR "
            "(weekday IS NULL AND day_of_month IS NOT NULL)",
            name="ck_recurrence_schedules_day_type",
        ),
        CheckConstraint(
            "weekday IS NULL OR weekday BETWEEN 0 AND 6",
            name="ck_recurrence_schedules_weekday",
        ),
        CheckConstraint(
            "day_of_month IS NULL OR day_of_month BETWEEN 1 AND 31",
            name="ck_recurrence_schedules_day_of_month",
        ),
        CheckConstraint(
            "occurrences_count >= 1",
            name="ck_recurrence_schedules_occurrences_positive",
        ),
        UniqueConstraint("recurrence_id", "weekday", name="uq_recurrence_schedule_weekday"),
        UniqueConstraint(
            "recurrence_id",
            "day_of_month",
            name="uq_recurrence_schedule_day_of_month",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    recurrence_id: Mapped[int] = mapped_column(
        ForeignKey("recurrence_rules.id", ondelete="CASCADE"),
        index=True,
    )
    weekday: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    day_of_month: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    occurrences_count: Mapped[int] = mapped_column(
        SmallInteger,
        default=1,
        server_default="1",
    )

    recurrence: Mapped[RecurrenceRule] = relationship(back_populates="schedules")


class RecurrenceException(Base):
    __tablename__ = "recurrence_exceptions"
    __table_args__ = (
        CheckConstraint(
            "occurrences_count >= 0",
            name="ck_recurrence_exceptions_occurrences_non_negative",
        ),
        CheckConstraint(
            "amount_override IS NULL OR amount_override > 0",
            name="ck_recurrence_exceptions_amount_positive",
        ),
        UniqueConstraint(
            "recurrence_id",
            "exception_date",
            name="uq_recurrence_exception_date",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    recurrence_id: Mapped[int] = mapped_column(
        ForeignKey("recurrence_rules.id", ondelete="CASCADE"),
        index=True,
    )
    exception_date: Mapped[date] = mapped_column(Date, index=True)
    occurrences_count: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")
    amount_override: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    reason: Mapped[str | None] = mapped_column(String(160), nullable=True)

    recurrence: Mapped[RecurrenceRule] = relationship(back_populates="exceptions")
