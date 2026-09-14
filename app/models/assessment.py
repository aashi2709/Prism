import uuid

from sqlalchemy import Boolean, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.concept import Concept
from app.models.user import User


class AssessmentAttempt(Base):
    __tablename__ = "assessment_attempts"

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

    question: Mapped[str] = mapped_column(Text)

    student_answer: Mapped[str] = mapped_column(Text)

    correct: Mapped[bool] = mapped_column(Boolean)

    mastery_before: Mapped[float] = mapped_column()

    mastery_after: Mapped[float] = mapped_column()
