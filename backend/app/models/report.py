
import uuid

from sqlalchemy import (
    ForeignKey,
    UniqueConstraint,
    Text,
    String,
    DateTime,
    Index,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column,relationship

from app.database.base import Base


class Report(Base):
    __tablename__ = "reports"

    report_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("cases.case_id", ondelete="CASCADE"),
        nullable=False,
    )

    findings: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    impression: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    llm_model: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    report_status: Mapped[str | None] = mapped_column(
        String(20),
        server_default=text("'DRAFT'"),
        nullable=True
    )

    generated_at: Mapped[DateTime | None] = mapped_column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP"),
        nullable=True
    )

    __table_args__ = (
        UniqueConstraint(
            "case_id",
            name="uq_reports_case_id"
        ),
        Index("idx_reports_case_id", "case_id"),
    )

    case: Mapped["Case"] = relationship(
        back_populates="report"
    )
