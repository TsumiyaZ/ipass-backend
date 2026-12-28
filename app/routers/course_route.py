from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.database.dbconnect import get_db
from app.schemas.course import (
    CourseCreate,
    CourseJoinRequest,
    CourseJoinResponse,
    CourseMemberAddRequest,
    CourseMemberResponse,
    CourseResponse,
)
from app.services import course_service

router = APIRouter(prefix="/api/v1/courses", tags=["Courses"])

@router.get("", response_model=list[CourseResponse])
def get_courses(
    instructor_id: Annotated[int | None, Query(gt=0)] = None,
    student_id: Annotated[int | None, Query(gt=0)] = None,
    db: Session = Depends(get_db),
):
    return course_service.get_course(db, instructor_id=instructor_id, student_id=student_id)

@router.post("", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
def create_course(
    payload: CourseCreate,
    db: Session = Depends(get_db),
):
    return course_service.create_course(db, payload)

@router.post("/join", response_model=CourseJoinResponse)
def join_course(
    payload: CourseJoinRequest,
    db: Session = Depends(get_db),
):
    return course_service.join_course(db, payload)

@router.post(
    "/{course_id}/members",
    response_model=CourseMemberResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_course_member(
    course_id: Annotated[int, Path(gt=0)],
    payload: CourseMemberAddRequest,
    db: Session = Depends(get_db),
):
    return course_service.add_course_member(db, course_id, payload)

@router.delete(
    "/{course_id}/members/{email}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_course_member(
    course_id: Annotated[int, Path(gt=0)],
    email: Annotated[str, Path(min_length=3, max_length=100)],
    db: Session = Depends(get_db),
):
    course_service.remove_course_member(db, course_id, email)