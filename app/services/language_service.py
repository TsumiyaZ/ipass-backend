from sqlalchemy.orm import Session
from app.models.tables import Languages
from app.repositories import langauge_repo

def get_languages(db: Session) -> list[Languages]:
    return langauge_repo.get_languages(db)