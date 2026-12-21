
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
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Prediction(Base):

    __tablename__ = "predictions"

    __table_args__ = (
        CheckConstraint(
            "cardiomegaly_probability BETWEEN 0 AND 1",
            name="predictions_cardiomegaly_probability_check"
        ),

        CheckConstraint(
            "pleural_effusion_probability BETWEEN 0 AND 1",
            name="predictions_pleural_effusion_probability_check"
        ),

        UniqueConstraint(
            "case_id",
            name="uq_predictions_case_id"
        ),

        CheckConstraint(
            "atelectasis_probability BETWEEN 0 AND 1",
            name="predictions_atelectasis_probability_check"
        ),

        Index("idx_predictions_case_id", "case_id"),
    )

    prediction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("cases.case_id", ondelete="CASCADE"),
        nullable=False,
    )

    cardiomegaly_probability: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    pleural_effusion_probability: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    atelectasis_probability: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    model_version: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    created_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP"),
        nullable=True
    )

    case: Mapped["Case"] = relationship(
        back_populates="prediction"
    )
