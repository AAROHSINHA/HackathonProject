"""What the pipeline removed or changed. Holds no patient data."""

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base


class RejectedRow(Base):
    __tablename__ = "rejected_rows"

    id: Mapped[int] = mapped_column(primary_key=True)
    file: Mapped[str] = mapped_column(String(40))
    row_number: Mapped[int]
    reason: Mapped[str] = mapped_column(Text)


class CleaningCount(Base):
    __tablename__ = "cleaning_report"

    id: Mapped[int] = mapped_column(primary_key=True)
    file: Mapped[str] = mapped_column(String(40))
    action: Mapped[str] = mapped_column(String(20))
    rule: Mapped[str] = mapped_column(Text)
    rows: Mapped[int]
