
import uuid

from fastapi import APIRouter, HTTPException

from app.api.schemas import (
    AnswerRequest,
    AnswerResponse,
    AssessmentRequest,
    AssessmentResponse,
    PracticeQuestionResponse,
    PracticeSubmissionRequest,
    PracticeSubmissionResponse,
    ConceptMasteryResponse,
    DashboardResponse,
    RecommendationResponse,
    LearnerRegistrationRequest,
    LearnerRegistrationResponse,
)
from app.recommendations.service import get_recommendations
from app.quizzes.service import submit_answer
from app.rag.answer import answer_question
from app.practice.service import (
    get_practice_questions,
    get_practice_question,
    submit_practice_answer,
    get_concept_mastery,
)
from app.db.database import SessionLocal
from app.models.concept import Concept
from app.models.mastery import ConceptMastery
from app.models.user import User

from app.dashboard.service import (
    get_dashboard_data,
    get_practice_curriculum,
)


router = APIRouter()


@router.post("/answer", response_model=AnswerResponse)
def answer(request: AnswerRequest):
    try:
        user_id = uuid.UUID(request.user_id)

        result = answer_question(
            query=request.question,
            user_id=user_id,
            target_concept_id=request.target_concept_id,
            limit=3,
        )

        return AnswerResponse(
            user_id=request.user_id,
            target_concept_id=request.target_concept_id,
            question=request.question,
            answer=result["answer"],
            effective_mastery=result["target_effective_mastery"],
            language_level=result["adaptation"]["language_level"],
            coverage_level=result["adaptation"]["coverage_level"],
        )

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post(
    "/assessment/submit",
    response_model=AssessmentResponse,
)
def submit_assessment(request: AssessmentRequest):
    try:
        user_id = uuid.UUID(request.user_id)
        concept_id = uuid.UUID(request.concept_id)

        result = submit_answer(
            user_id=user_id,
            concept_id=concept_id,
            question=request.question,
            student_answer=request.student_answer,
            correct=request.correct,
        )

        return AssessmentResponse(**result)

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


# Keep this static curriculum route BEFORE dynamic practice routes.
@router.get("/practice/curriculum/{user_id}")
def practice_curriculum(user_id: str):
    try:
        parsed_user_id = uuid.UUID(user_id)
        return get_practice_curriculum(parsed_user_id)

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


@router.get(
    "/practice/{concept_code}",
    response_model=list[PracticeQuestionResponse],
)
def practice_questions(concept_code: str):
    try:
        return get_practice_questions(concept_code)

    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get(
    "/practice/{concept_code}/{question_id}",
    response_model=PracticeQuestionResponse,
)
def practice_question(concept_code: str, question_id: str):
    try:
        return get_practice_question(concept_code, question_id)

    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post(
    "/practice/submit",
    response_model=PracticeSubmissionResponse,
)
def practice_submit(request: PracticeSubmissionRequest):
    try:
        user_id = uuid.UUID(request.user_id)

        result = submit_practice_answer(
            user_id=user_id,
            concept_code=request.concept_code,
            question_id=request.question_id,
            student_answer=request.student_answer,
        )

        return PracticeSubmissionResponse(**result)

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get(
    "/practice/{concept_code}/mastery/{user_id}",
    response_model=ConceptMasteryResponse,
)
def practice_concept_mastery(concept_code: str, user_id: str):
    try:
        parsed_user_id = uuid.UUID(user_id)

        result = get_concept_mastery(
            user_id=parsed_user_id,
            concept_code=concept_code,
        )

        return ConceptMasteryResponse(**result)

    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get(
    "/dashboard/{user_id}",
    response_model=DashboardResponse,
)
def dashboard(user_id: str):
    try:
        parsed_user_id = uuid.UUID(user_id)

        result = get_dashboard_data(parsed_user_id)

        return DashboardResponse(**result)

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get(
    "/recommendations/{user_id}",
    response_model=list[RecommendationResponse],
)
def recommendations(user_id: str, limit: int = 5):
    try:
        parsed_user_id = uuid.UUID(user_id)

        if limit < 1 or limit > 20:
            raise HTTPException(
                status_code=400,
                detail="Limit must be between 1 and 20.",
            )

        result = get_recommendations(
            user_id=parsed_user_id,
            limit=limit,
        )

        return result

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc



@router.post(
    "/users/register",
    response_model=LearnerRegistrationResponse,
    status_code=201,
)
def register_learner(request: LearnerRegistrationRequest):
    name = request.name.strip()

    if not name:
        raise HTTPException(
            status_code=422,
            detail="Learner name cannot be empty.",
        )

    with SessionLocal() as session:
        concepts = session.query(Concept).order_by(Concept.subject, Concept.name).all()
        if not concepts:
            raise HTTPException(
                status_code=503,
                detail="PRISM curriculum is not initialized yet. Please try again later.",
            )

        learner = User(name=name)
        session.add(learner)
        session.flush()
        session.add_all(
            ConceptMastery(
                user_id=learner.id,
                concept_id=concept.id,
                mastery=0.0,
                confidence=1.0,
            )
            for concept in concepts
        )
        session.commit()

        return LearnerRegistrationResponse(
            user_id=str(learner.id),
            name=learner.name,
        )
