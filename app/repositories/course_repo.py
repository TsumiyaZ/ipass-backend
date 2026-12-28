from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.models.tables import Courses, Roles, UserCourses, Users

def get_courses(db: Session, instructor_id: int | None = None, student_id: int | None = None) -> list[Courses]:
    stmt = select(Courses)
    if instructor_id is not None:
        stmt = stmt.where(Courses.instructor_id == instructor_id)
    elif student_id is not None:
        stmt = stmt.join(UserCourses, UserCourses.course_id == Courses.course_id).where(UserCourses.user_id == student_id)
    stmt = stmt.order_by(Courses.course_id.desc())

    return list(db.scalars(stmt).all())

def get_course_by_id(db: Session, course_id: int) -> Courses | None:
    return db.get(Courses, course_id)

def find_duplicate_course(db: Session, instructor_id: int, course_code: str, semester: str) -> Courses | None:
    stmt = select(Courses).where(
        Courses.instructor_id == instructor_id,
        func.upper(Courses.course_code) == course_code.upper(),
        Courses.semester == semester,
    )
    return db.scalar(stmt)

def create_course(db: Session, instructor_id: int, course_code: str, course_name: str, semester: str) -> Courses:
    course = Courses(
        instructor_id=instructor_id,
        course_code=course_code,
        course_name=course_name,
        semester=semester,
    )

    db.add(course)
    db.commit()
    db.refresh(course)
    return course

def find_active_student_by_id(db: Session, student_id: int) -> Users | None:
    stmt = (select(Users).join(Roles, Roles.role_id == Users.role_id).where(
        Users.user_id == student_id,
        Roles.role_name == "STUDENT",
        Users.status == "ACTIVE",
    ))
    return db.scalar(stmt)

def find_active_student_by_email(db: Session, email: str) -> Users | None:
    stmt = (
        select(Users)
        .join(Roles, Roles.role_id == Users.role_id)
        .where(
            func.lower(Users.email) == email.lower(),
            Roles.role_name == "STUDENT",
            Users.status == "ACTIVE",
        )
    )
    return db.scalar(stmt)

def find_enrollment(db: Session, user_id: int, course_id: int) -> UserCourses | None:
    stmt = select(UserCourses).where(
        UserCourses.user_id == user_id,
        UserCourses.course_id == course_id,
    )
    return db.scalar(stmt)

def add_course_member(db: Session, user_id: int, course_id: int) -> UserCourses:
    enrollment = UserCourses(
        user_id = user_id,
        course_id = course_id
    ) 
    db.add(enrollment)
    db.commit()
    db.refresh(enrollment)

    return enrollment

def remove_course_member(db: Session, enrollment: UserCourses) -> None:
    db.delete(enrollment)
    db.commit()