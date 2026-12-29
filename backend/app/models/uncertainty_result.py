import uuid
from datetime import datetime

from sqlalchemy import (
    Float,
    String,
    DateTime,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    Index,
    text
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class UncertaintyResult(Base):
    """
    US-16: one saved uncertainty result per case.

    This class describes the existing "uncertainty_results" table
    so Python can read and write its rows. It does not create or
    change the table.
    """

    __tablename__ = "uncertainty_results"

    __table_args__ = (
        CheckConstraint(
            "uncertainty_score BETWEEN 0 AND 1",
            name="uncertainty_results_uncertainty_score_check"
        ),

        UniqueConstraint(
            "case_id",
            name="uq_uncertainty_results_case_id"
        ),

        Index("idx_uncertainty_case_id", "case_id"),
    )

    uncertainty_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("cases.case_id", ondelete="CASCADE"),
        nullable=False,
    )

    uncertainty_score: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    uncertainty_level: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    created_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP"),
        nullable=True
    )
