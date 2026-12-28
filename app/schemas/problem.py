from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

LibraryConstraintMode = Literal["UNRESTRICTED", "NO_LIBRARY", "STANDARD_ONLY"]
LibraryRuleType = Literal["ALLOWED", "FORBIDDEN"]

class ProblemLibraryItem(BaseModel):
    library_name: str = Field(min_length=1, max_length=100)
    rule_type: LibraryRuleType

class ProblemLibraryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    problem_lib_id: int
    library_name: str
    rule_type: LibraryRuleType

class TestCaseItem(BaseModel):
    input_data: str = ""
    expected_output: str = Field(min_length=1)
    is_public: bool = False
    score_weight: float = Field(default=10.0, gt=0, le=999.99)
    order_no: int = Field(default=1, ge=1)

class TestCaseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    test_case_id: int
    input_data: str
    expected_output: str
    is_public: bool
    score_weight: float
    order_no: int

class ProblemLanguageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    language_id: int

class ProblemBase(BaseModel):
    problem_code: str = Field(min_length=1, max_length=30)
    title: str = Field(min_length=1, max_length=200)
    statement: str = Field(min_length=1)
    category: str | None = Field(default=None, max_length=100)
    input_description: str | None = None
    output_description: str | None = None
    reference_language_id: int = Field(gt=0)
    reference_solution: str = Field(min_length=1)
    max_score: float = Field(default=100.0, gt=0, le=999.99)
    time_limit_sec: float = Field(default=2.0, gt=0, le=60.0)
    memory_limit_mb: int = Field(default=256, ge=16, le=2048)
    library_constraint_mode: LibraryConstraintMode = "UNRESTRICTED"
    semantic_threshold: float = Field(default=95.0, ge=0, le=100)
    allowed_language_ids: list[int] = Field(min_length=1)
    libraries: list[ProblemLibraryItem] = Field(default_factory=list)
    test_cases: list[TestCaseItem] = Field(min_length=1)

class ProblemCreate(ProblemBase):
    instructor_id: int = Field(gt=0)


class ProblemUpdate(ProblemBase):
    instructor_id: int = Field(gt=0)


class ProblemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    problem_id: int
    instructor_id: int
    problem_code: str
    title: str
    statement: str
    category: str | None
    input_description: str | None
    output_description: str | None
    reference_language_id: int
    reference_solution: str
    max_score: float
    time_limit_sec: float
    memory_limit_mb: int
    library_constraint_mode: LibraryConstraintMode
    semantic_threshold: float
    created_at: datetime
    updated_at: datetime
    problem_languages: list[ProblemLanguageResponse]
    problem_libraries: list[ProblemLibraryResponse]
    test_cases: list[TestCaseResponse]