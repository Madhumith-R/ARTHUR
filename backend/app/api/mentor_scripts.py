"""Mentor script generation API endpoints."""
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.models import Lesson, LearningUnit
from app.services.content_generators import MentorScriptService


router = APIRouter(prefix="/mentor-scripts", tags=["mentor-scripts"])


class MentorScriptGenerateRequest(BaseModel):
    lesson_id: int
    include_activities: bool = True
    target_audience: str = "intermediate learners"


def _normalize_to_list(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item) for item in value if str(item).strip()]
    if isinstance(value, str):
        return [item.strip() for item in value.split(",") if item.strip()]
    return []


@router.post("/generate")
async def generate_mentor_script(
    request: MentorScriptGenerateRequest,
    db: Session = Depends(get_db),
):
    """Generate a mentor teaching script from an existing lesson."""
    lesson = db.query(Lesson).filter(Lesson.id == request.lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    unit = db.query(LearningUnit).filter(LearningUnit.id == lesson.learning_unit_id).first()
    if not unit:
        raise HTTPException(status_code=404, detail="Learning unit not found")

    objectives = _normalize_to_list(getattr(unit, "learning_outcomes", None))
    if not objectives:
        objectives = _normalize_to_list(getattr(unit, "objectives", None))
    if not objectives:
        objectives = [f"Understand the core ideas in {unit.title}"]

    duration_minutes = getattr(lesson, "estimated_time", None) or 30

    result = await MentorScriptService.generate_mentor_script(
        topic=unit.title,
        duration_minutes=duration_minutes,
        learning_objectives=objectives,
        target_audience=request.target_audience,
        include_activities=request.include_activities,
    )

    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error", "Mentor script generation failed"))

    return result
