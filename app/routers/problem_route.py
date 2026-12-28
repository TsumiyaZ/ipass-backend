from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.database.dbconnect import get_db
from app.schemas.problem import ProblemCreate, ProblemResponse, ProblemUpdate
from app.services import problem_service

router = APIRouter(prefix="/api/v1/problems", tags=["Problems"])

@router.get("", response_model=list[ProblemResponse])
def get_problems(
    instructor_id: Annotated[int | None, Query(gt=0)] = None,
    db: Session = Depends(get_db),
):
    return problem_service.get_problems(db, instructor_id=instructor_id)

@router.post("", response_model=ProblemResponse, status_code=status.HTTP_201_CREATED)
def create_problem(
    payload: ProblemCreate,
    db: Session = Depends(get_db),
):
    return problem_service.create_problem(db, payload)

@router.put("/{problem_id}", response_model=ProblemResponse)
def update_problem(
    problem_id: Annotated[int, Path(gt=0)],
    payload: ProblemUpdate,
    db: Session = Depends(get_db),
):
    return problem_service.update_problem(db, problem_id, payload)

@router.delete("/{problem_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_problem(
    problem_id: Annotated[int, Path(gt=0)],
    instructor_id: Annotated[int, Query(gt=0)],
    db: Session = Depends(get_db),
):
    problem_service.delete_problem(db, problem_id, instructor_id)