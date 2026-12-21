
import uuid

from sqlalchemy import (
    CheckConstraint,
    UniqueConstraint,
    ForeignKey,
    Integer,
    Float,
    Index,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column,relationship

from app.database.base import Base


class SimilarCase(Base):
    __tablename__ = "similar_cases"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("cases.case_id", ondelete="CASCADE"),
        nullable=False
    )

    similar_case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("cases.case_id"),
        nullable=False
    )

    similarity_score: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    rank: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "similarity_score >= 0 AND similarity_score <= 1",
            name="similar_cases_similarity_score_check"
        ),
        CheckConstraint(
            "case_id <> similar_case_id",
            name="similar_cases_check"
        ),
        UniqueConstraint(
            "case_id",
            "rank",
            name="similar_cases_case_id_rank_key"
        ),
        Index("idx_similar_cases_case_id", "case_id"),
    )

    case: Mapped["Case"] = relationship(
        back_populates="similar_cases",
        foreign_keys=[case_id]
    )
