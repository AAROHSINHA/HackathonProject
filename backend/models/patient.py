from datetime import date

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base


class Patient(Base):
    __tablename__ = "patients"

    # The made-up ID from the pipeline, never the original one.
    id: Mapped[str] = mapped_column(String(18), primary_key=True)
    birth_date: Mapped[date]
    death_date: Mapped[date | None]
    gender: Mapped[str | None] = mapped_column(String(10))
    flag_death_before_birth: Mapped[bool]
