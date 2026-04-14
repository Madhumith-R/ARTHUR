"""Localization API endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.services.localization_service import LocalizationService


router = APIRouter(prefix="/localization", tags=["localization"])


class TranslatePayload(BaseModel):
    content: str
    source_language: str = "en"
    target_language: str = "es"
    content_type: str = "lesson"


class LocalizeCoursePayload(BaseModel):
    course_id: int
    target_language: str
    target_locale: str | None = None
    include_cultural_adaptation: bool = True


@router.get("/languages")
async def get_supported_languages():
    """Return supported localization languages."""
    return {
        "languages": LocalizationService.get_supported_languages(),
        "count": len(LocalizationService.get_supported_languages()),
    }


@router.post("/translate")
async def translate_content(payload: TranslatePayload):
    """Translate ad-hoc content between languages."""
    result = await LocalizationService.translate_content(
        content=payload.content,
        source_language=payload.source_language,
        target_language=payload.target_language,
        content_type=payload.content_type,
    )
    if not result.get("success", False):
        raise HTTPException(status_code=500, detail=result.get("error", "Translation failed"))
    return result


@router.post("/course")
async def localize_course(payload: LocalizeCoursePayload, db: Session = Depends(get_db)):
    """Localize a full course."""
    try:
        result = await LocalizationService.localize_course(
            db=db,
            course_id=payload.course_id,
            target_language=payload.target_language,
            target_locale=payload.target_locale,
            include_cultural_adaptation=payload.include_cultural_adaptation,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
