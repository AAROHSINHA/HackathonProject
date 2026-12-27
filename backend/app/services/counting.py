"""Counts patients matching a set of filters. Only the number ever leaves."""

import re

from sqlalchemy import func, or_, select
from sqlalchemy.dialects.postgresql import distinct_on
from sqlalchemy.orm import Session

from app.schemas import Filters
from models import Condition, Medication, Observation, Patient

# A trailing "(disorder)" or "(finding)" in a condition name.
TRAILING_BRACKET = r"\s*\([^()]*\)$"


def with_age(statement, column, filters: Filters):
    if filters.min_age is not None:
        statement = statement.where(column >= filters.min_age)
    if filters.max_age is not None:
        statement = statement.where(column <= filters.max_age)
    return statement


def first_drug_starts(drug: str):
    """One row per patient: the earliest start of the drug."""
    value = drug.lower()
    whole_word = rf"\m{re.escape(value)}\M"
    matches = or_(
        Medication.code == value,
        Medication.generic_name.regexp_match(whole_word, flags="i"),
        Medication.description.regexp_match(whole_word, flags="i"),
    )
    return (
        select(Medication.patient_id, Medication.start_date, Medication.age_at_event)
        .where(matches)
        .ext(distinct_on(Medication.patient_id))
        .order_by(Medication.patient_id, Medication.start_time)
        .cte("first_drug")
    )


def condition_patients(filters: Filters):
    value = filters.condition.lower()
    name = func.lower(func.regexp_replace(Condition.description, TRAILING_BRACKET, ""))
    first = (
        select(Condition.patient_id, Condition.age_at_event)
        .where(or_(Condition.code == value, name == value))
        .ext(distinct_on(Condition.patient_id))
        .order_by(Condition.patient_id, Condition.start_date)
        .subquery()
    )
    statement = select(first.c.patient_id)
    # With a drug in the query, age is measured at the drug start instead.
    return statement if filters.drug else with_age(statement, first.c.age_at_event, filters)


def lab_patients(filters: Filters, first_drug):
    statement = select(Observation.patient_id).where(Observation.code == filters.lab)
    if filters.above is not None:
        statement = statement.where(Observation.value_num > filters.above)
    if filters.below is not None:
        statement = statement.where(Observation.value_num < filters.below)
    if filters.after_first_drug:
        statement = statement.join(
            first_drug, first_drug.c.patient_id == Observation.patient_id
        ).where(Observation.observed_date > first_drug.c.start_date)
    if not (filters.drug or filters.condition):
        statement = with_age(statement, Observation.age_at_event, filters)
    return statement


def count_patients(session: Session, filters: Filters) -> int:
    """Age is taken at the first drug start, else the first diagnosis, else the test."""
    groups = []
    first_drug = None

    if filters.drug:
        first_drug = first_drug_starts(filters.drug)
        groups.append(with_age(select(first_drug.c.patient_id), first_drug.c.age_at_event, filters))
    if filters.condition:
        groups.append(condition_patients(filters))
    if filters.lab:
        groups.append(lab_patients(filters, first_drug))

    statement = select(func.count()).select_from(Patient)
    for group in groups:
        statement = statement.where(Patient.id.in_(group))
    return session.scalar(statement)
