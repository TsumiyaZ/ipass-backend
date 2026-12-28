from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class CourseCreate(BaseModel):
    instructor_id: int = Field(gt=0)
    course_code: str = Field(min_length=1, max_length=20)
    course_name: str = Field(min_length=1, max_length=150)
    semester: str = Field(min_length=1, max_length=20)

class CourseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    course_id: int
    instructor_id: int
    course_code: str
    course_name: str
    semester: str
    created_at: datetime

class CourseJoinRequest(BaseModel):
    student_id: int = Field(gt=0)
    course_id: int = Field(gt=0)

class CourseJoinResponse(BaseModel):
    course_id: int
    already_enrolled: bool
    message: str | None = None

class CourseMemberAddRequest(BaseModel):
    email: str = Field(min_length=3, max_length=100)

class CourseMemberResponse(BaseModel):
    course_id: int
    user_id: int
    email: str
    fullname: str