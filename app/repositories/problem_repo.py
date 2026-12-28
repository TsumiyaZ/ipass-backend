from datetime import datetime, timezone

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session, selectinload

from app.models.tables import (
    ExamProblems,
    Exams,
    Languages,
    ProblemLanguages,
    ProblemLibraries,
    Problems,
    Submissions,
    TestCases,
)

def _problem_load_options():
    return (
        selectinload(Problems.problem_languages),
        selectinload(Problems.problem_libraries),
        selectinload(Problems.test_cases),
    )

def get_problems(db: Session, instructor_id: int | None = None) -> list[Problems]:
    stmt = select(Problems).options(*_problem_load_options())
    if instructor_id is not None:
        stmt = stmt.where(Problems.instructor_id == instructor_id)
    stmt = stmt.order_by(Problems.problem_id.desc())
    return list(db.scalars(stmt).all())

def get_problem_by_id(db: Session, problem_id: int) -> Problems | None:
    stmt = (
        select(Problems)
        .options(*_problem_load_options())
        .where(Problems.problem_id == problem_id)
    )
    return db.scalar(stmt)

def find_problem_by_code(db: Session, problem_code: str) -> Problems | None:
    stmt = (
        select(Problems)
        .options(*_problem_load_options())
        .where(func.upper(Problems.problem_code) == problem_code.upper())
    )
    return db.scalar(stmt)

def get_active_language_ids(db: Session, language_ids: list[int]) -> set[int]:
    stmt = select(Languages.language_id).where(
        Languages.language_id.in_(language_ids),
        Languages.is_active.is_(True),
    )
    return set(db.scalars(stmt).all())

def has_open_or_closed_exam(db: Session, problem_id: int) -> bool:
    stmt = (
        select(ExamProblems.exam_problem_id)
        .join(Exams, Exams.exam_id == ExamProblems.exam_id)
        .where(
            ExamProblems.problem_id == problem_id,
            Exams.status != "DRAFT",
        )
        .limit(1)
    )
    return db.scalar(stmt) is not None

def has_submissions(db: Session, problem_id: int) -> bool:
    stmt = (
        select(Submissions.submission_id)
        .join(ExamProblems, ExamProblems.exam_problem_id == Submissions.exam_problem_id)
        .where(ExamProblems.problem_id == problem_id)
        .limit(1)
    )
    return db.scalar(stmt) is not None

def is_used_in_any_exam(db: Session, problem_id: int) -> bool:
    stmt = (
        select(ExamProblems.exam_problem_id)
        .where(ExamProblems.problem_id == problem_id)
        .limit(1)
    )
    return db.scalar(stmt) is not None

def create_problem(
    db: Session,
    problem: Problems,
    allowed_language_ids: list[int],
    libraries: list[ProblemLibraries],
    test_cases: list[TestCases],
) -> Problems:
    db.add(problem)
    db.flush()

    db.add_all([
        ProblemLanguages(problem_id=problem.problem_id, language_id=lang_id)
        for lang_id in allowed_language_ids
    ])
    for lib in libraries:
        lib.problem_id = problem.problem_id
    for tc in test_cases:
        tc.problem_id = problem.problem_id

    db.add_all(libraries)
    db.add_all(test_cases)

    db.commit()
    return get_problem_by_id(db, problem.problem_id) or problem

def update_problem(
    db: Session,
    problem: Problems,
    allowed_language_ids: list[int],
    libraries: list[ProblemLibraries],
    test_cases: list[TestCases],
) -> Problems:
    problem.updated_at = datetime.now(timezone.utc)

    db.execute(delete(ProblemLanguages).where(ProblemLanguages.problem_id == problem.problem_id))
    db.execute(delete(ProblemLibraries).where(ProblemLibraries.problem_id == problem.problem_id))
    db.execute(delete(TestCases).where(TestCases.problem_id == problem.problem_id))
    db.flush()

    db.add_all([
        ProblemLanguages(problem_id=problem.problem_id, language_id=lang_id)
        for lang_id in allowed_language_ids
    ])
    for lib in libraries:
        lib.problem_id = problem.problem_id
    for tc in test_cases:
        tc.problem_id = problem.problem_id

    db.add_all(libraries)
    db.add_all(test_cases)

    db.commit()
    return get_problem_by_id(db, problem.problem_id) or problem

def delete_problem(db: Session, problem_id: int) -> None:
    db.execute(delete(Problems).where(Problems.problem_id == problem_id))
    db.commit()