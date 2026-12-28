from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.tables import Courses
from app.repositories import course_repo
from app.schemas.course import (
    CourseCreate,
    CourseJoinRequest,
    CourseJoinResponse,
    CourseMemberAddRequest,
    CourseMemberResponse,
)

def get_course(db: Session, instructor_id: int | None = None, student_id: int | None = None) -> list[Courses]:
    if instructor_id is not None and student_id is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="กรุณาระบุเฉพาะ instructor_id หรือ student_id อย่างใดอย่างหนึ่ง",
        )
    return course_repo.get_courses(db, instructor_id=instructor_id, student_id=student_id)

def create_course(db: Session, payload: CourseCreate) -> Courses:
    course_code = payload.course_code.strip().upper()
    course_name = payload.course_name.strip()
    semester = payload.semester.strip()

    if not course_code or not course_name or not semester:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="กรุณากรอก course_code, course_name และ semester ให้ครบถ้วน",
        )

    existing = course_repo.find_duplicate_course(
        db,
        instructor_id=payload.instructor_id,
        course_code=course_code,
        semester=semester,
    )

    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="รายวิชานี้ในภาคเรียนนี้มีอยู่แล้ว",
        )

    try:
        return course_repo.create_course(
            db,
            instructor_id=payload.instructor_id,
            course_code=course_code,
            course_name=course_name,
            semester=semester,
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ไม่พบข้อมูลอาจารย์ผู้สอน (instructor_id ไม่ถูกต้อง)",
        )

def join_course(db: Session, payload: CourseJoinRequest) -> CourseJoinResponse:
    course = course_repo.get_course_by_id(db, payload.course_id)
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ไม่พบรายวิชาที่ระบุ",
        )

    student = course_repo.find_active_student_by_id(db, payload.student_id)
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ไม่พบข้อมูลนักศึกษาที่ระบุ หรือ นักศึกษาไม่ได้อยู่ในสถานะ ACTIVE",
        )

    enrolled = course_repo.find_enrollment(
        db,
        user_id=student.user_id,
        course_id=course.course_id,
    )
    if enrolled is not None:
        return CourseJoinResponse(
            course_id=course.course_id,
            already_enrolled=True,
            message="นักศึกษาได้เข้าร่วมรายวิชานี้แล้ว"
        )

    try:
        course_repo.add_course_member(
            db,
            user_id=student.user_id,
            course_id=course.course_id,
        )
    except IntegrityError:
        db.rollback()
        return CourseJoinResponse(
            course_id=course.course_id,
            already_enrolled=True,
            message="นักศึกษาได้เข้าร่วมรายวิชานี้แล้ว"
        )

    return CourseJoinResponse(
        course_id=course.course_id,
        already_enrolled=False,
        message="เข้าร่วมรายวิชาสำเร็จ"
    )

def add_course_member(db: Session, course_id: int, payload: CourseMemberAddRequest) -> CourseMemberResponse:
    course = course_repo.get_course_by_id(db, course_id)
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ไม่พบรายวิชานี้",
        )

    email = payload.email.strip().lower()
    student = course_repo.find_active_student_by_email(db, email)
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ไม่พบนิสิตที่ใช้อีเมลนี้ หรือบัญชีถูกระงับ",
        )

    enrolled = course_repo.find_enrollment(db, user_id=student.user_id, course_id=course.course_id)
    if enrolled is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="นิสิตคนนี้อยู่ในรายวิชานี้แล้ว",
        )

    course_repo.add_course_member(db, user_id=student.user_id, course_id=course.course_id)
    return CourseMemberResponse(
        course_id=course.course_id,
        user_id=student.user_id,
        email=student.email,
        fullname=student.fullname,
    )

def remove_course_member(db: Session, course_id: int, email: str) -> None:
    course = course_repo.get_course_by_id(db, course_id)
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ไม่พบรายวิชานี้",
        )

    student = course_repo.find_active_student_by_email(db, email.strip().lower())
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ไม่พบนิสิตที่ใช้อีเมลนี้",
        )

    enrollment = course_repo.find_enrollment(db, user_id=student.user_id, course_id=course.course_id)
    if enrollment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="นิสิตคนนี้ไม่ได้อยู่ในรายวิชานี้",
        )

    course_repo.remove_course_member(db, enrollment)