from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.database.dbconnect import get_db
from app.schemas.exam import (
    ExamCreate,
    ExamPaperResponse,
    ExamResponse,
    ExamSubmissionResponse,
    ExamUpdate,
)
from app.services import exam_service

router = APIRouter(prefix="/api/v1/exams", tags=["Exams"])


@router.get("", response_model=list[ExamResponse])
def get_exams(
    instructor_id: Annotated[int | None, Query(gt=0)] = None,
    student_id: Annotated[int | None, Query(gt=0)] = None,
    db: Session = Depends(get_db),
):
    return exam_service.get_exams(db, instructor_id=instructor_id, student_id=student_id)


@router.post("", response_model=ExamResponse, status_code=status.HTTP_201_CREATED)
def create_exam(
    payload: ExamCreate,
    db: Session = Depends(get_db),
):
    return exam_service.create_exam(db, payload)


@router.put("/{exam_id}", response_model=ExamResponse)
def update_exam(
    exam_id: Annotated[int, Path(gt=0)],
    payload: ExamUpdate,
    db: Session = Depends(get_db),
):
    return exam_service.update_exam(db, exam_id, payload)


@router.get("/{exam_id}/paper", response_model=ExamPaperResponse)
def get_exam_paper(
    exam_id: Annotated[int, Path(gt=0)],
    student_id: Annotated[int, Query(gt=0)],
    db: Session = Depends(get_db),
):
    return exam_service.get_exam_paper(db, exam_id, student_id)


@router.get("/{exam_id}/submissions", response_model=list[ExamSubmissionResponse])
def get_exam_submissions(
    exam_id: Annotated[int, Path(gt=0)],
    instructor_id: Annotated[int, Query(gt=0)],
    db: Session = Depends(get_db),
):
    return exam_service.get_exam_submissions(db, exam_id, instructor_id)