from datetime import date

from sqlalchemy import ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base


class Condition(Base):
    __tablename__ = "conditions"
    __table_args__ = (Index("ix_conditions_code_patient", "code", "patient_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[str] = mapped_column(ForeignKey("patients.id"), index=True)
    encounter_id: Mapped[str | None] = mapped_column(String(18))
    start_date: Mapped[date]
    stop_date: Mapped[date | None]
    code: Mapped[str] = mapped_column(String(32))
    description: Mapped[str | None] = mapped_column(Text)
    age_at_event: Mapped[int]
    flag_stop_before_start: Mapped[bool]
    flag_after_death: Mapped[bool]
