from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.dbconnect import get_db
from app.schemas.language import LanguageResponse
from app.services import language_service

router = APIRouter(prefix="/api/v1/languages", tags=["Languages"])

@router.get("", response_model=list[LanguageResponse])
def get_languages(db: Session = Depends(get_db)):
    return language_service.get_languages(db)
