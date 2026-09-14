import uuid

from sqlalchemy import Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.concept import Concept
from app.models.user import User


class ConceptMastery(Base):
    __tablename__ = "concept_mastery"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id"),
        index=True,
    )

    concept_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("concepts.id"),
        index=True,
    )

    mastery: Mapped[float] = mapped_column(
        Float,
        default=0.0,
    )

    confidence: Mapped[float] = mapped_column(
        Float,
        default=1.0,
    )
