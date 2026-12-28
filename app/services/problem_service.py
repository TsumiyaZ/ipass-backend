from decimal import Decimal
from dataclasses import dataclass

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.tables import ProblemLibraries, Problems, TestCases
from app.repositories import problem_repo
from app.schemas.problem import ProblemBase, ProblemCreate, ProblemUpdate

@dataclass
class _PreparedProblemParts:
    problem_code: str
    title: str
    statement: str
    reference_solution: str
    allowed_language_ids: list[int]
    libraries: list[ProblemLibraries]
    test_cases: list[TestCases]

def _prepare_problem_parts(db: Session, payload: ProblemBase) -> _PreparedProblemParts:
    problem_code = payload.problem_code.strip().upper()
    title = payload.title.strip()
    statement = payload.statement.strip()
    reference_solution = payload.reference_solution.strip()

    if not problem_code or not title or not statement or not reference_solution:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="กรุณากรอก problem_code, title, statement และ reference_solution ให้ครบถ้วน",
        )

    # ตัด language_id ซ้ำออกโดยคงลำดับเดิม
    allowed_lang_ids = list(dict.fromkeys(payload.allowed_language_ids))
    if any(lang_id <= 0 for lang_id in allowed_lang_ids):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="allowed_language_ids ต้องเป็นจำนวนเต็มบวกทั้งหมด",
        )

    # ตรวจสอบว่า reference_language_id อยู่ใน allowed_language_ids ด้วย
    if payload.reference_language_id not in allowed_lang_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="reference_language_id ต้องอยู่ในรายการ allowed_language_ids ด้วย",
        )

    # ตรวจสอบว่า allowed_language_ids มีอยู่ในฐานข้อมูลและเปิดใช้งานอยู่
    active_lang_ids = problem_repo.get_active_language_ids(db, allowed_lang_ids)
    missing_ids = set(allowed_lang_ids) - active_lang_ids
    if missing_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"ไม่พบภาษาที่เปิดใช้งานสำหรับ language_id: {sorted(missing_ids)}",
        )

    # ตรวจชื่อ library ซ้ำและปั้น ORM list
    libraries: list[ProblemLibraries] = []
    seen_libs: set[str] = set()
    for item in payload.libraries:
        lib_name = item.library_name.strip()
        if not lib_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="library_name ห้ามเป็นค่าว่าง",
            )
        if lib_name.lower() in seen_libs:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"พบชื่อ library ซ้ำกันในรายการ: {lib_name}",
            )
        seen_libs.add(lib_name.lower())
        libraries.append(ProblemLibraries(library_name=lib_name, rule_type=item.rule_type))

    # ปั้น ORM list ของ test_cases
    test_cases = [
        TestCases(
            input_data=tc.input_data,
            expected_output=tc.expected_output,
            is_public=tc.is_public,
            score_weight=Decimal(str(tc.score_weight)),
            order_no=tc.order_no,
        )
        for tc in payload.test_cases
    ]

    return _PreparedProblemParts(
        problem_code=problem_code,
        title=title,
        statement=statement,
        reference_solution=reference_solution,
        allowed_language_ids=allowed_lang_ids,
        libraries=libraries,
        test_cases=test_cases,
    )

def get_problems(db: Session, instructor_id: int | None = None) -> list[Problems]:
    return problem_repo.get_problems(db, instructor_id=instructor_id)

def create_problem(db: Session, payload: ProblemCreate) -> Problems:
    parts = _prepare_problem_parts(db, payload)

    if problem_repo.find_problem_by_code(db, parts.problem_code) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="รหัสโจทย์ (problem_code) นี้มีอยู่แล้ว",
        )

    problem = Problems(
        instructor_id=payload.instructor_id,
        reference_language_id=payload.reference_language_id,
        problem_code=parts.problem_code,
        title=parts.title,
        statement=parts.statement,
        category=payload.category.strip() if payload.category else None,
        input_description=payload.input_description.strip() if payload.input_description else None,
        output_description=payload.output_description.strip() if payload.output_description else None,
        max_score=Decimal(str(payload.max_score)),
        time_limit_sec=Decimal(str(payload.time_limit_sec)),
        memory_limit_mb=payload.memory_limit_mb,
        library_constraint_mode=payload.library_constraint_mode,
        semantic_threshold=Decimal(str(payload.semantic_threshold)),
        reference_solution=parts.reference_solution,
    )

    try:
        return problem_repo.create_problem(
            db,
            problem,
            parts.allowed_language_ids,
            parts.libraries,
            parts.test_cases,
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ข้อมูลอ้างอิงไม่ถูกต้อง (เช่น instructor_id ไม่มีอยู่ในระบบ)",
        )

def update_problem(db: Session, problem_id: int, payload: ProblemUpdate) -> Problems:
    problem = problem_repo.get_problem_by_id(db, problem_id)
    if problem is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ไม่พบโจทย์ที่ระบุ",
        )

    if problem.instructor_id != payload.instructor_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="ไม่มีสิทธิ์แก้ไขโจทย์ของอาจารย์ท่านอื่น",
        )

    if problem_repo.has_open_or_closed_exam(db, problem_id) or problem_repo.has_submissions(db, problem_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="ไม่สามารถแก้ไขโจทย์ได้ เนื่องจากถูกใช้งานในรอบสอบที่เปิด/ปิดแล้ว หรือมีนิสิตส่งคำตอบแล้ว",
        )

    parts = _prepare_problem_parts(db, payload)

    existing = problem_repo.find_problem_by_code(db, parts.problem_code)
    if existing is not None and existing.problem_id != problem_id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="รหัสโจทย์ (problem_code) นี้ถูกใช้งานโดยโจทย์อื่นแล้ว",
        )

    problem.reference_language_id = payload.reference_language_id
    problem.problem_code = parts.problem_code
    problem.title = parts.title
    problem.statement = parts.statement
    problem.category = payload.category.strip() if payload.category else None
    problem.input_description = payload.input_description.strip() if payload.input_description else None
    problem.output_description = payload.output_description.strip() if payload.output_description else None
    problem.max_score = Decimal(str(payload.max_score))
    problem.time_limit_sec = Decimal(str(payload.time_limit_sec))
    problem.memory_limit_mb = payload.memory_limit_mb
    problem.library_constraint_mode = payload.library_constraint_mode
    problem.semantic_threshold = Decimal(str(payload.semantic_threshold))
    problem.reference_solution = parts.reference_solution

    try:
        return problem_repo.update_problem(
            db,
            problem,
            parts.allowed_language_ids,
            parts.libraries,
            parts.test_cases,
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ไม่สามารถอัปเดตโจทย์ได้ ข้อมูลอ้างอิงไม่ถูกต้อง",
        )

def delete_problem(db: Session, problem_id: int, instructor_id: int) -> None:
    problem = problem_repo.get_problem_by_id(db, problem_id)
    if problem is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ไม่พบโจทย์ที่ระบุ",
        )

    if problem.instructor_id != instructor_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="ไม่มีสิทธิ์ลบโจทย์ของอาจารย์ท่านอื่น",
        )

    if problem_repo.is_used_in_any_exam(db, problem_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="ไม่สามารถลบโจทย์ได้ เนื่องจากถูกผูกไว้กับรอบสอบแล้ว",
        )

    problem_repo.delete_problem(db, problem_id)