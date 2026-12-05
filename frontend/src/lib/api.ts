
const API_BASE_URL = "/api";

export interface AnswerRequest {
  user_id: string;
  target_concept_id: string;
  question: string;
}

export interface AnswerResponse {
  user_id: string;
  target_concept_id: string;
  question: string;
  answer: string;
  effective_mastery: number;
  language_level: string;
  coverage_level: string;
}

export interface AssessmentRequest {
  user_id: string;
  concept_id: string;
  question: string;
  student_answer: string;
  correct: boolean;
}

export interface AssessmentResponse {
  attempt_id: string;
  correct: boolean;
  mastery_before: number;
  mastery_after: number;
}

export interface PracticeQuestion {
  id: string;
  concept_code: string;
  question: string;
  difficulty: string;
}

export interface PracticeSubmissionRequest {
  user_id: string;
  concept_code: string;
  question_id: string;
  student_answer: string;
}

export interface PracticeSubmissionResponse {
  attempt_id: string;
  correct: boolean;
  expected_answer: string;
  explanation: string;
  mastery_before: number;
  mastery_after: number;
  difficulty: string;
}

export interface ConceptMasteryResponse {
  concept_code: string;
  mastery: number;
}

export interface DashboardSubject {
  name: string;
  total: number;
  mastered: number;
  learning: number;
  needs_review: number;
  average_mastery: number;
}

export interface DashboardConcept {
  code: string;
  name: string;
  subject: string;
  mastery: number;
  status: "mastered" | "learning" | "needs_review";
}

export interface DashboardResponse {
  total_concepts: number;
  mastered: number;
  learning: number;
  needs_review: number;
  average_mastery: number;
  subjects: DashboardSubject[];
  concepts: DashboardConcept[];
}

export interface Recommendation {
  concept_code: string;
  concept_name: string;
  subject: string;
  mastery: number;
  priority_score: number;
  recommendation_type: string;
  reason: string;
  suggested_action: string;
  related_concept: string | null;
}

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let message = "Something went wrong.";

    try {
      const error = await response.json();
      message = error.detail || message;
    } catch {
      message = await response.text() || message;
    }

    throw new Error(message);
  }

  return response.json();
}

export async function answerQuestion(
  request: AnswerRequest,
): Promise<AnswerResponse> {
  const response = await fetch(`${API_BASE_URL}/answer`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(request),
  });

  return handleResponse<AnswerResponse>(response);
}

export async function submitAssessment(
  request: AssessmentRequest,
): Promise<AssessmentResponse> {
  const response = await fetch(`${API_BASE_URL}/assessment/submit`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(request),
  });

  return handleResponse<AssessmentResponse>(response);
}

export async function getPracticeQuestions(
  conceptCode: string,
): Promise<PracticeQuestion[]> {
  const response = await fetch(
    `${API_BASE_URL}/practice/${encodeURIComponent(conceptCode)}`,
  );

  return handleResponse<PracticeQuestion[]>(response);
}

export async function getPracticeQuestion(
  conceptCode: string,
  questionId: string,
): Promise<PracticeQuestion> {
  const response = await fetch(
    `${API_BASE_URL}/practice/${encodeURIComponent(conceptCode)}/${encodeURIComponent(questionId)}`,
  );

  return handleResponse<PracticeQuestion>(response);
}

export async function submitPracticeAnswer(
  request: PracticeSubmissionRequest,
): Promise<PracticeSubmissionResponse> {
  const response = await fetch(`${API_BASE_URL}/practice/submit`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(request),
  });

  return handleResponse<PracticeSubmissionResponse>(response);
}

export async function getConceptMastery(
  userId: string,
  conceptCode: string,
): Promise<ConceptMasteryResponse> {
  const response = await fetch(
    `${API_BASE_URL}/practice/${encodeURIComponent(conceptCode)}/mastery/${encodeURIComponent(userId)}`,
  );

  return handleResponse<ConceptMasteryResponse>(response);
}

export async function getDashboardData(
  userId: string,
): Promise<DashboardResponse> {
  const response = await fetch(
    `${API_BASE_URL}/dashboard/${encodeURIComponent(userId)}`,
  );

  return handleResponse<DashboardResponse>(response);
}

export async function getRecommendations(
  userId: string,
  limit: number = 5,
): Promise<Recommendation[]> {
  const response = await fetch(
    `${API_BASE_URL}/recommendations/${encodeURIComponent(userId)}?limit=${limit}`,
  );

  return handleResponse<Recommendation[]>(response);
}

export interface LearnerRegistrationRequest {
  name: string;
}

export interface LearnerRegistrationResponse {
  user_id: string;
  name: string;
}

export async function registerLearner(
  request: LearnerRegistrationRequest,
): Promise<LearnerRegistrationResponse> {
  const response = await fetch(`${API_BASE_URL}/users/register`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(request),
  });

  return handleResponse<LearnerRegistrationResponse>(response);
}
