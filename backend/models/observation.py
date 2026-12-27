from datetime import date, datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base


class Observation(Base):
    __tablename__ = "observations"
    __table_args__ = (Index("ix_observations_code_value", "code", "value_num"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[str] = mapped_column(ForeignKey("patients.id"), index=True)
    encounter_id: Mapped[str | None] = mapped_column(String(18))
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    observed_date: Mapped[date]
    code: Mapped[str] = mapped_column(String(32))
    description: Mapped[str | None] = mapped_column(Text)
    value: Mapped[str | None] = mapped_column(Text)
    value_num: Mapped[float | None]
    units: Mapped[str | None] = mapped_column(String(32))
    value_type: Mapped[str | None] = mapped_column(String(10))
    age_at_event: Mapped[int]
    flag_after_death: Mapped[bool]
