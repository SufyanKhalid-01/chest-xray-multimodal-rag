
import uuid
from datetime import datetime

from sqlalchemy import (
    String,
    DateTime,
    ForeignKey,
    CheckConstraint,
    Index,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column,relationship

from app.database.base import Base


class Case(Base):
    __tablename__ = "cases"

    __table_args__ = (
        CheckConstraint(
            "status IN ('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED')",
            name="cases_status_check"
        ),
        Index("idx_cases_user_id", "user_id"),
        Index("idx_cases_analysis_date", "analysis_date"),
    )

    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    report_number: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=False
    )

    status: Mapped[str | None] = mapped_column(
        String(20),
        server_default=text("'PENDING'"),
        nullable=True
    )

    analysis_date: Mapped[datetime | None] = mapped_column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP"),
        nullable=True
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    user: Mapped["User"] = relationship(
    "app.models.user.User",
        back_populates="cases"
    )

    images: Mapped[list["CaseImage"]] = relationship(
        back_populates="case",
        cascade="all, delete-orphan"
    )

    prediction: Mapped["Prediction | None"] = relationship(
        back_populates="case",
        uselist=False,
        cascade="all, delete-orphan"
    )

    report: Mapped["Report | None"] = relationship(
        back_populates="case",
        uselist=False,
        cascade="all, delete-orphan"
    )

    similar_cases: Mapped[list["SimilarCase"]] = relationship(
        back_populates="case",
        foreign_keys="SimilarCase.case_id",
        cascade="all, delete-orphan"
    )


