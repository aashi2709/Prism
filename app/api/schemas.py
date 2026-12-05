
from pydantic import BaseModel


class AnswerRequest(BaseModel):
    user_id: str
    target_concept_id: str
    question: str


class AnswerResponse(BaseModel):
    user_id: str
    target_concept_id: str
    question: str
    answer: str
    effective_mastery: float
    language_level: str
    coverage_level: str


class AssessmentRequest(BaseModel):
    user_id: str
    concept_id: str
    question: str
    student_answer: str
    correct: bool


class AssessmentResponse(BaseModel):
    attempt_id: str
    correct: bool
    mastery_before: float
    mastery_after: float


class PracticeQuestionResponse(BaseModel):
    id: str
    concept_code: str
    question: str
    difficulty: str


class PracticeSubmissionRequest(BaseModel):
    user_id: str
    concept_code: str
    question_id: str
    student_answer: str


class PracticeSubmissionResponse(BaseModel):
    attempt_id: str
    correct: bool
    expected_answer: str
    explanation: str
    mastery_before: float
    mastery_after: float
    difficulty: str

class ConceptMasteryResponse(BaseModel):
    concept_code: str
    mastery: float


class DashboardSubjectResponse(BaseModel):
    name: str
    total: int
    mastered: int
    learning: int
    needs_review: int
    not_started: int
    average_mastery: float


class DashboardConceptResponse(BaseModel):
    code: str
    name: str
    subject: str
    mastery: float
    status: str


class DashboardResponse(BaseModel):
    total_concepts: int
    mastered: int
    learning: int
    needs_review: int
    not_started: int
    average_mastery: float
    subjects: list[DashboardSubjectResponse]
    concepts: list[DashboardConceptResponse]




class RecommendationResponse(BaseModel):
    concept_code: str
    concept_name: str
    subject: str
    mastery: float
    priority_score: float
    recommendation_type: str
    reason: str
    suggested_action: str
    related_concept: str | None = None


class LearnerRegistrationRequest(BaseModel):
    name: str


class LearnerRegistrationResponse(BaseModel):
    user_id: str
    name: str
