from datetime import date, datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base


class Medication(Base):
    __tablename__ = "medications"
    __table_args__ = (
        Index("ix_medications_code_patient", "code", "patient_id"),
        Index("ix_medications_generic_patient", "generic_name", "patient_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[str] = mapped_column(ForeignKey("patients.id"), index=True)
    encounter_id: Mapped[str | None] = mapped_column(String(18))
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    stop_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    start_date: Mapped[date]
    stop_date: Mapped[date | None]
    code: Mapped[str] = mapped_column(String(32))
    description: Mapped[str | None] = mapped_column(Text)
    generic_name: Mapped[str] = mapped_column(Text)
    age_at_event: Mapped[int]
    flag_stop_before_start: Mapped[bool]
    flag_after_death: Mapped[bool]
