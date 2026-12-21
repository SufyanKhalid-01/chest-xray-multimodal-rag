
import uuid
from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    DateTime,
    ForeignKey,
    CheckConstraint,
    Index,
    text
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column , relationship

from app.database.base import Base


class CaseImage(Base):

    __tablename__ = "case_images"

    __table_args__ = (
        CheckConstraint(
            "image_type IN ('ORIGINAL', 'GRAD_CAM')",
            name="case_images_image_type_check"
        ),

        Index("idx_case_images_case_id", "case_id"),
    )

    image_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()")
    )

    case_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("cases.case_id", ondelete="CASCADE"),
        nullable=False
    )

    image_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    target_condition: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    file_path: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    created_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP"),
        nullable=True
    )

    case: Mapped["Case"] = relationship(
        back_populates="images"
    )
