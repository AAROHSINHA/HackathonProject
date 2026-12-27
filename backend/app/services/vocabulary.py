"""The conditions, drugs and lab tests that exist in the database. Names and codes only."""

import re
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import distinct_on
from sqlalchemy.orm import Session

from models import Condition, Medication, Observation
from app.services.counting import TRAILING_BRACKET


@dataclass(frozen=True)
class Vocabulary:
    conditions: dict[str, str]  # code -> name
    drugs: list[str]
    labs: dict[str, tuple[str, str | None]]  # code -> (name, unit)

    def has_drug(self, value: str) -> bool:
        whole_word = re.compile(rf"\b{re.escape(value.lower())}\b")
        return any(whole_word.search(name) for name in self.drugs)


_cache: Vocabulary | None = None


def one_per_code(session: Session, model, *columns):
    statement = (
        select(model.code, *columns)
        .ext(distinct_on(model.code))
        .order_by(model.code, *columns)
    )
    return session.execute(statement).all()


def load_vocabulary(session: Session) -> Vocabulary:
    """Read once and reuse. Restart the server after reloading the data."""
    global _cache
    if _cache is None:
        conditions = {
            code: re.sub(TRAILING_BRACKET, "", name or "")
            for code, name in one_per_code(session, Condition, Condition.description)
        }
        drugs = session.scalars(
            select(Medication.generic_name).distinct().order_by(Medication.generic_name)
        ).all()
        labs = {
            code: (name, unit)
            for code, name, unit in one_per_code(
                session, Observation, Observation.description, Observation.units
            )
        }
        vocabulary = Vocabulary(conditions, list(drugs), labs)
        # An empty database is not cached, so loading data later is picked up.
        if not conditions and not drugs and not labs:
            return vocabulary
        _cache = vocabulary
    return _cache
