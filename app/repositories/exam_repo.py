from datetime import datetime, timezone

from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.tables import (
    ExamProblems,
    ExamWhitelists,
    Exams,
    Problems,
    Roles,
    Submissions,
    UserCourses,
    Users,
)

def _exam_load_options():
    return [
        selectinload(Exams.exam_problems),
        selectinload(Exams.exam_whitelists),
    ]

def get_exams(db: Session, instructor_id: int | None = None) -> list[Exams]:
    stmt = select(Exams).options(*_exam_load_options())
    if instructor_id is not None:
        stmt = stmt.where(Exams.instructor_id == instructor_id)
    stmt = stmt.order_by(Exams.created_at.desc())
    return db.scalars(stmt).all()

def get_exams_for_student(db: Session, student_id: int, student_email: str) -> list[Exams]:
    whitelisted = (
        select(ExamWhitelists.whitelist_id)
        .where(
            ExamWhitelists.exam_id == Exams.exam_id,
            or_(
                ExamWhitelists.student_id == student_id,
                func.lower(ExamWhitelists.student_email) == student_email.lower(),
            ),
        )
        .exists()
    )
    stmt = (
        select(Exams)
        .options(*_exam_load_options())
        .join(UserCourses, UserCourses.course_id == Exams.course_id)
        .where(
            UserCourses.user_id == student_id,
            Exams.is_approved.is_(True),
            Exams.status == "OPEN",
            or_(Exams.is_public.is_(True), whitelisted),
        )
        .order_by(Exams.opens_at.desc(), Exams.exam_id.desc())
    )
    return list(db.scalars(stmt).all())

def get_exam_with_paper_details(db: Session, exam_id: int) -> Exams | None:
    stmt = (
        select(Exams)
        .options(
            selectinload(Exams.exam_whitelists),
            selectinload(Exams.exam_problems)
            .selectinload(ExamProblems.problem)
            .selectinload(Problems.problem_languages),
            selectinload(Exams.exam_problems)
            .selectinload(ExamProblems.problem)
            .selectinload(Problems.problem_libraries),
            selectinload(Exams.exam_problems)
            .selectinload(ExamProblems.problem)
            .selectinload(Problems.test_cases),
        )
        .where(Exams.exam_id == exam_id)
    )
    return db.scalar(stmt)

def get_instructor_problem_ids(db: Session, instructor_id: int, problem_ids: list[int]) -> set[int]:
    stmt = select(Problems.problem_id).where(
        Problems.instructor_id == instructor_id,
        Problems.problem_id.in_(problem_ids),
    )
    return set(db.scalars(stmt).all())

def find_students_by_emails(db: Session, emails: list[str]) -> dict[str, int]:
    if not emails:
        return {}
    lowered = [email.lower() for email in emails]
    stmt = (
        select(Users.email, Users.user_id)
        .join(Roles, Roles.role_id == Users.role_id)
        .where(
            func.lower(Users.email).in_(lowered),
            Roles.role_name == "STUDENT",
        )
    )
    return {email.lower(): user_id for email, user_id in db.execute(stmt).all()}

def has_exam_submissions(db: Session, exam_id: int) -> bool:
    stmt = (
        select(Submissions.submission_id)
        .join(ExamProblems, ExamProblems.exam_problem_id == Submissions.exam_problem_id)
        .where(ExamProblems.exam_id == exam_id)
        .limit(1)
    )
    return db.scalar(stmt) is not None

def get_exam_by_id(db: Session, exam_id: int) -> Exams | None:
    stmt = (
        select(Exams)
        .options(*_exam_load_options())
        .where(Exams.exam_id == exam_id)
    )
    return db.scalar(stmt)

def create_exam(
    db: Session,
    exam: Exams,
    exam_problems: list[ExamProblems],
    whitelists: list[ExamWhitelists],
) -> Exams:
    db.add(exam)
    db.flush()  # เจน exam.exam_id ก่อนโดยยังไม่ commit

    for ep in exam_problems:
        ep.exam_id = exam.exam_id
    for wl in whitelists:
        wl.exam_id = exam.exam_id

    db.add_all(exam_problems)
    db.add_all(whitelists)

    db.commit()
    return get_exam_by_id(db, exam.exam_id) or exam

def update_exam(
    db: Session,
    exam: Exams,
    exam_problems: list[ExamProblems] | None,
    whitelists: list[ExamWhitelists],
) -> Exams:
    exam.updated_at = datetime.now(timezone.utc)

    if exam_problems is not None:
        db.execute(delete(ExamProblems).where(ExamProblems.exam_id == exam.exam_id))
        db.flush()
        for ep in exam_problems:
            ep.exam_id = exam.exam_id
        db.add_all(exam_problems)

    db.execute(delete(ExamWhitelists).where(ExamWhitelists.exam_id == exam.exam_id))
    db.flush()
    for wl in whitelists:
        wl.exam_id = exam.exam_id
    db.add_all(whitelists)

    db.commit()
    return get_exam_by_id(db, exam.exam_id) or exam

def get_exam_submissions(db: Session, exam_id: int) -> list[Submissions]:
    stmt = (
        select(Submissions)
        .join(ExamProblems, ExamProblems.exam_problem_id == Submissions.exam_problem_id)
        .options(
            selectinload(Submissions.student),
            selectinload(Submissions.exam_problem).selectinload(ExamProblems.problem),
            selectinload(Submissions.evaluation_results),
            selectinload(Submissions.submission_test_results),
        )
        .where(ExamProblems.exam_id == exam_id)
        .order_by(Submissions.submitted_at.desc(), Submissions.submission_id.desc())
    )
    return list(db.scalars(stmt).all())