from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import cast

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.tables import ExamProblems, ExamWhitelists, Exams
from app.repositories import course_repo, exam_repo
from app.schemas.exam import (
    EvaluationResultResponse,
    ExamBase,
    ExamCreate,
    ExamPaperResponse,
    ExamResponse,
    ExamSubmissionResponse,
    ExamUpdate,
    PaperProblemResponse,
    PaperTestCaseResponse,
    SubmissionTestResultResponse,
)
from app.schemas.problem import LibraryConstraintMode, ProblemLibraryResponse


@dataclass
class _PreparedExamParts:
    title: str
    description: str | None
    room_code: str | None
    opens_at: datetime
    closes_at: datetime
    exam_problems: list[ExamProblems]
    whitelists: list[ExamWhitelists]


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _prepare_exam_parts(db: Session, instructor_id: int, payload: ExamBase) -> _PreparedExamParts:
    title = payload.title.strip()
    if not title:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="กรุณากรอกชื่อรอบสอบ (title)",
        )

    description = payload.description.strip() or None if payload.description is not None else None
    room_code = payload.room_code.strip() or None if payload.room_code is not None else None

    opens_at = _ensure_utc(payload.opens_at)
    closes_at = _ensure_utc(payload.closes_at)
    if closes_at <= opens_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="เวลาปิดสอบ (closes_at) ต้องมากกว่าเวลาเปิดสอบ (opens_at)",
        )

    course = course_repo.get_course_by_id(db, payload.course_id)
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ไม่พบรายวิชาที่ระบุ",
        )
    if course.instructor_id != instructor_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="ไม่มีสิทธิ์จัดการรอบสอบในรายวิชาของอาจารย์ท่านอื่น",
        )

    problem_ids = [item.problem_id for item in payload.problems]
    if len(problem_ids) != len(set(problem_ids)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="พบ problem_id ซ้ำกันในชุดข้อสอบ",
        )

    owned_ids = exam_repo.get_instructor_problem_ids(db, instructor_id, problem_ids)
    missing_ids = set(problem_ids) - owned_ids
    if missing_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"ไม่พบโจทย์หรือไม่มีสิทธิ์ใช้ problem_id: {sorted(missing_ids)}",
        )

    exam_problems = [
        ExamProblems(
            problem_id=item.problem_id,
            assigned_score=Decimal(str(item.assigned_score)),
            order_no=item.order_no,
        )
        for item in payload.problems
    ]

    cleaned_emails = [raw.strip().lower() for raw in payload.whitelist_emails if raw.strip()]
    unique_emails = list(dict.fromkeys(cleaned_emails))
    email_to_student_id = exam_repo.find_students_by_emails(db, unique_emails)
    whitelists = [
        ExamWhitelists(
            student_email=email,
            student_id=email_to_student_id.get(email),
        )
        for email in unique_emails
    ]

    return _PreparedExamParts(
        title=title,
        description=description,
        room_code=room_code,
        opens_at=opens_at,
        closes_at=closes_at,
        exam_problems=exam_problems,
        whitelists=whitelists,
    )


def get_exams(
    db: Session,
    instructor_id: int | None = None,
    student_id: int | None = None,
) -> list[ExamResponse]:
    if instructor_id is not None and student_id is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="กรุณาระบุเฉพาะ instructor_id หรือ student_id อย่างใดอย่างหนึ่ง",
        )

    if student_id is not None:
        student = course_repo.find_active_student_by_id(db, student_id)
        if student is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="ไม่พบบัญชีนิสิตที่ใช้งานได้",
            )
        exams = exam_repo.get_exams_for_student(db, student.user_id, student.email)
        responses: list[ExamResponse] = []
        for exam in exams:
            resp = ExamResponse.model_validate(exam)
            resp.room_code = None
            resp.exam_whitelists = []
            responses.append(resp)
        return responses

    exams = exam_repo.get_exams(db, instructor_id=instructor_id)
    return [ExamResponse.model_validate(exam) for exam in exams]


def create_exam(db: Session, payload: ExamCreate) -> Exams:
    parts = _prepare_exam_parts(db, payload.instructor_id, payload)

    exam = Exams(
        course_id=payload.course_id,
        instructor_id=payload.instructor_id,
        title=parts.title,
        description=parts.description,
        room_code=parts.room_code,
        is_public=payload.is_public,
        opens_at=parts.opens_at,
        closes_at=parts.closes_at,
        allow_review=payload.allow_review,
        leaderboard_enabled=payload.leaderboard_enabled,
        status="DRAFT",
        is_approved=False,
    )

    try:
        return exam_repo.create_exam(db, exam, parts.exam_problems, parts.whitelists)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ไม่สามารถสร้างรอบสอบได้ ข้อมูลอ้างอิงไม่ถูกต้อง",
        )


def update_exam(db: Session, exam_id: int, payload: ExamUpdate) -> Exams:
    exam = exam_repo.get_exam_by_id(db, exam_id)
    if exam is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ไม่พบรอบสอบที่ระบุ",
        )

    if exam.instructor_id != payload.instructor_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="ไม่มีสิทธิ์แก้ไขรอบสอบของอาจารย์ท่านอื่น",
        )

    if payload.status == "OPEN" and not payload.is_approved:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ต้องอนุมัติรอบสอบ (is_approved=true) ก่อนเปิดสอบ (status='OPEN')",
        )

    parts = _prepare_exam_parts(db, payload.instructor_id, payload)

    if exam_repo.has_exam_submissions(db, exam_id):
        existing_ids = {ep.problem_id for ep in exam.exam_problems}
        new_ids = {ep.problem_id for ep in parts.exam_problems}
        if existing_ids != new_ids:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="ไม่สามารถเปลี่ยนชุดโจทย์ได้ เนื่องจากมีนิสิตส่งคำตอบในรอบสอบนี้แล้ว",
            )
        exam_problems_to_save = None
    else:
        exam_problems_to_save = parts.exam_problems

    exam.course_id = payload.course_id
    exam.title = parts.title
    exam.description = parts.description
    exam.room_code = parts.room_code
    exam.is_public = payload.is_public
    exam.opens_at = parts.opens_at
    exam.closes_at = parts.closes_at
    exam.allow_review = payload.allow_review
    exam.leaderboard_enabled = payload.leaderboard_enabled
    exam.is_approved = payload.is_approved
    exam.status = payload.status

    try:
        return exam_repo.update_exam(db, exam, exam_problems_to_save, parts.whitelists)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ไม่สามารถอัปเดตรอบสอบได้ ข้อมูลอ้างอิงไม่ถูกต้อง",
        )


def get_exam_paper(db: Session, exam_id: int, student_id: int) -> ExamPaperResponse:
    student = course_repo.find_active_student_by_id(db, student_id)
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ไม่พบบัญชีนิสิตที่ใช้งานได้",
        )

    exam = exam_repo.get_exam_with_paper_details(db, exam_id)
    if exam is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ไม่พบรอบสอบที่ระบุ",
        )

    if not exam.is_approved or exam.status != "OPEN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="รอบสอบนี้ยังไม่เปิดให้เข้าสอบ",
        )

    if course_repo.find_enrollment(db, student.user_id, exam.course_id) is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="นิสิตยังไม่ได้ลงทะเบียนในรายวิชานี้",
        )

    if not exam.is_public:
        is_listed = any(
            wl.student_id == student.user_id
            or wl.student_email.lower() == student.email.lower()
            for wl in exam.exam_whitelists
        )
        if not is_listed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="นิสิตไม่ได้อยู่ในรายชื่อ Whitelist ของรอบสอบนี้",
            )

    now = datetime.now(timezone.utc)
    if now < _ensure_utc(exam.opens_at):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="ยังไม่ถึงเวลาเปิดสอบ",
        )
    if now >= _ensure_utc(exam.closes_at):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="หมดเวลาทำข้อสอบแล้ว",
        )

    paper_problems: list[PaperProblemResponse] = []
    for ep in sorted(exam.exam_problems, key=lambda item: (item.order_no, item.exam_problem_id)):
        p = ep.problem
        public_cases = sorted(
            [tc for tc in p.test_cases if tc.is_public],
            key=lambda tc: (tc.order_no, tc.test_case_id),
        )
        paper_problems.append(
            PaperProblemResponse(
                exam_problem_id=ep.exam_problem_id,
                problem_id=p.problem_id,
                problem_code=p.problem_code,
                title=p.title,
                statement=p.statement,
                category=p.category,
                input_description=p.input_description,
                output_description=p.output_description,
                assigned_score=float(ep.assigned_score),
                order_no=ep.order_no,
                time_limit_sec=float(p.time_limit_sec),
                memory_limit_mb=p.memory_limit_mb,
                library_constraint_mode=cast(LibraryConstraintMode, p.library_constraint_mode),
                allowed_language_ids=[pl.language_id for pl in p.problem_languages],
                libraries=[ProblemLibraryResponse.model_validate(lib) for lib in p.problem_libraries],
                public_test_cases=[PaperTestCaseResponse.model_validate(tc) for tc in public_cases],
            )
        )

    return ExamPaperResponse(
        exam_id=exam.exam_id,
        course_id=exam.course_id,
        title=exam.title,
        description=exam.description,
        opens_at=exam.opens_at,
        closes_at=exam.closes_at,
        allow_review=exam.allow_review,
        leaderboard_enabled=exam.leaderboard_enabled,
        problems=paper_problems,
    )


def get_exam_submissions(
    db: Session,
    exam_id: int,
    instructor_id: int,
) -> list[ExamSubmissionResponse]:
    exam = exam_repo.get_exam_by_id(db, exam_id)
    if exam is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ไม่พบรอบสอบที่ระบุ",
        )

    if exam.instructor_id != instructor_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="ไม่มีสิทธิ์ดูผลการส่งของอาจารย์ท่านอื่น",
        )

    submissions = exam_repo.get_exam_submissions(db, exam_id)
    results: list[ExamSubmissionResponse] = []
    for sub in submissions:
        evaluation = (
            EvaluationResultResponse.model_validate(sub.evaluation_results)
            if sub.evaluation_results is not None
            else None
        )
        results.append(
            ExamSubmissionResponse(
                submission_id=sub.submission_id,
                exam_problem_id=sub.exam_problem_id,
                problem_id=sub.exam_problem.problem_id,
                problem_code=sub.exam_problem.problem.problem_code,
                student_id=sub.student_id,
                student_email=sub.student.email,
                student_fullname=sub.student.fullname,
                language_id=sub.language_id,
                attempt_no=sub.attempt_no,
                source_code=sub.source_code,
                status=sub.status,
                passed_cases=sub.passed_cases,
                total_cases=sub.total_cases,
                runtime_ms=sub.runtime_ms,
                memory_kb=sub.memory_kb,
                error_message=sub.error_message,
                submitted_at=sub.submitted_at,
                evaluation=evaluation,
                test_results=[
                    SubmissionTestResultResponse.model_validate(tr)
                    for tr in sub.submission_test_results
                ],
            )
        )
    return results