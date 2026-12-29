from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.problem import LibraryConstraintMode, ProblemLibraryResponse

ExamStatus = Literal["DRAFT", "OPEN", "CLOSED"]

# 1. Schemas สำหรับการสร้างและแก้ไข Exam และการจัดการ Problem และ Whitelist ของ Exam
class ExamProblemItem(BaseModel):
    problem_id: int = Field(gt=0)
    assigned_score: float = Field(default=100.0, gt=0, le=999.99)
    order_no: int = Field(default=1, ge=1)

class ExamProblemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    exam_problem_id: int
    problem_id: int
    assigned_score: float
    order_no: int

class ExamWhitelistResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    whitelist_id: int
    student_email: str
    student_id: int | None
    added_at: datetime

class ExamBase(BaseModel):
    course_id: int = Field(gt=0)
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    room_code: str | None = Field(default=None, max_length=50)
    is_public: bool = True
    opens_at: datetime
    closes_at: datetime
    allow_review: bool = False
    leaderboard_enabled: bool = True
    problems: list[ExamProblemItem] = Field(min_length=1)
    whitelist_emails: list[str] = Field(default_factory=list)

class ExamCreate(ExamBase):
    instructor_id: int = Field(gt=0)

class ExamUpdate(ExamBase):
    instructor_id: int = Field(gt=0)
    is_approved: bool = False
    status: ExamStatus = "DRAFT"

class ExamResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    exam_id: int
    course_id: int
    instructor_id: int
    title: str
    description: str | None
    room_code: str | None
    is_public: bool
    opens_at: datetime
    closes_at: datetime
    allow_review: bool
    leaderboard_enabled: bool
    status: ExamStatus
    is_approved: bool
    created_at: datetime
    updated_at: datetime
    exam_problems: list[ExamProblemResponse]
    exam_whitelists: list[ExamWhitelistResponse]

# 2. Schemas สำหรับการตอบกลับข้อมูลของ Paper และ Test Case ของแต่ละ Problem ใน Exam

class PaperTestCaseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    test_case_id: int
    input_data: str
    expected_output: str
    order_no: int

class PaperProblemResponse(BaseModel):
    exam_problem_id: int
    problem_id: int
    problem_code: str
    title: str
    statement: str
    category: str | None
    input_description: str | None
    output_description: str | None
    assigned_score: float
    order_no: int
    time_limit_sec: float
    memory_limit_mb: int
    library_constraint_mode: LibraryConstraintMode
    allowed_language_ids: list[int]
    libraries: list[ProblemLibraryResponse]
    public_test_cases: list[PaperTestCaseResponse]

class ExamPaperResponse(BaseModel):
    exam_id: int
    course_id: int
    title: str
    description: str | None
    opens_at: datetime
    closes_at: datetime
    allow_review: bool
    leaderboard_enabled: bool
    problems: list[PaperProblemResponse]

# 3. Schemas สำหรับการตอบกลับข้อมูลของ Submission และ Evaluation Result ของแต่ละ Problem ใน Exam
class SubmissionTestResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    sub_test_result_id: int
    test_case_id: int
    is_passed: bool
    actual_output: str | None
    runtime_ms: int | None

class EvaluationResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    evaluation_id: int
    evaluation_method: str
    library_compliant: bool
    final_score: float
    semantic_similarity: float | None
    logic_similarity: float | None
    code_quality_score: float | None
    ai_feedback: str | None
    evaluated_at: datetime

class ExamSubmissionResponse(BaseModel):
    submission_id: int
    exam_problem_id: int
    problem_id: int
    problem_code: str
    student_id: int
    student_email: str
    student_fullname: str
    language_id: int
    attempt_no: int
    source_code: str
    status: str
    passed_cases: int
    total_cases: int
    runtime_ms: int | None
    memory_kb: int | None
    error_message: str | None
    submitted_at: datetime
    evaluation: EvaluationResultResponse | None
    test_results: list[SubmissionTestResultResponse]