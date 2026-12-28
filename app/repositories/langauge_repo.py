from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.tables import Languages


def get_languages(db: Session) -> list[Languages]:
    # select * from Languages where is_active = True order_by langaage_id
    stmt = (
        select(Languages)
        .where(Languages.is_active.is_(True))
        .order_by(Languages.language_id)
    )
    return list(db.scalars(stmt).all())