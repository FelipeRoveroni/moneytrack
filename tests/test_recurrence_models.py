from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import (
    Category,
    RecurrenceException,
    RecurrenceFrequency,
    RecurrenceRule,
    RecurrenceSchedule,
    TransactionType,
)


def test_create_weekly_recurrence_with_different_occurrence_counts(
    db_session: Session,
) -> None:
    category = Category(name="Transporte", color="#2563EB")
    recurrence = RecurrenceRule(
        description="Ônibus para o trabalho",
        amount=Decimal("6.35"),
        type=TransactionType.EXPENSE,
        frequency=RecurrenceFrequency.WEEKLY,
        start_date=date(2026, 8, 26),
        category=category,
        schedules=[
            RecurrenceSchedule(weekday=0, occurrences_count=2),
            RecurrenceSchedule(weekday=1, occurrences_count=2),
            RecurrenceSchedule(weekday=2, occurrences_count=2),
            RecurrenceSchedule(weekday=3, occurrences_count=1),
            RecurrenceSchedule(weekday=4, occurrences_count=2),
        ],
    )
    db_session.add(recurrence)
    db_session.commit()
    db_session.refresh(recurrence)

    assert recurrence.id is not None
    assert len(recurrence.schedules) == 5
    thursday = next(schedule for schedule in recurrence.schedules if schedule.weekday == 3)
    assert thursday.occurrences_count == 1


def test_create_exception_that_skips_one_date(db_session: Session) -> None:
    recurrence = RecurrenceRule(
        description="Combustível",
        amount=Decimal("200.00"),
        type=TransactionType.EXPENSE,
        frequency=RecurrenceFrequency.MONTHLY,
        start_date=date(2026, 8, 1),
        schedules=[RecurrenceSchedule(day_of_month=10, occurrences_count=1)],
        exceptions=[
            RecurrenceException(
                exception_date=date(2026, 12, 10),
                occurrences_count=0,
                reason="Viagem cancelada",
            )
        ],
    )
    db_session.add(recurrence)
    db_session.commit()
    db_session.refresh(recurrence)

    assert recurrence.exceptions[0].occurrences_count == 0
    assert recurrence.exceptions[0].reason == "Viagem cancelada"


def test_reject_schedule_with_weekday_and_day_of_month(db_session: Session) -> None:
    recurrence = RecurrenceRule(
        description="Regra inválida",
        amount=Decimal("10.00"),
        type=TransactionType.EXPENSE,
        frequency=RecurrenceFrequency.WEEKLY,
        start_date=date(2026, 8, 26),
        schedules=[
            RecurrenceSchedule(
                weekday=0,
                day_of_month=1,
                occurrences_count=1,
            )
        ],
    )
    db_session.add(recurrence)

    with pytest.raises(IntegrityError):
        db_session.commit()

