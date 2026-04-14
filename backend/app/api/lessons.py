"""Lesson generation API endpoints."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.services.lesson_service import LessonService

router = APIRouter(prefix="/lessons", tags=["lessons"])


# Pydantic schemas
class LessonGenerate(BaseModel):
    learning_unit_id: int
    include_scenarios: bool = False
    bloom_level: Optional[str] = None
    prerequisites: Optional[List[str]] = None


class LessonAdapt(BaseModel):
    lesson_id: int
    learner_level: str
    learning_style: str
    interests: str = ""
    performance_data: str = ""


class LessonUpdate(BaseModel):
    content: Optional[str] = None
    metadata: Optional[dict] = None


# Endpoints
@router.post("/generate", status_code=status.HTTP_201_CREATED)
async def generate_lesson(
    lesson_data: LessonGenerate,
    db: Session = Depends(get_db)
):
    """Generate a lesson using LLM."""
    try:
        lesson = await LessonService.generate_lesson(
            db=db,
            learning_unit_id=lesson_data.learning_unit_id,
            include_scenarios=lesson_data.include_scenarios,
            bloom_level=lesson_data.bloom_level,
            prerequisites=lesson_data.prerequisites
        )
        return lesson
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/adapt")
async def adapt_lesson(
    adapt_data: LessonAdapt,
    db: Session = Depends(get_db)
):
    """Adapt lesson for specific learner profile."""
    try:
        adapted = await LessonService.adapt_lesson(
            db=db,
            lesson_id=adapt_data.lesson_id,
            learner_level=adapt_data.learner_level,
            learning_style=adapt_data.learning_style,
            interests=adapt_data.interests,
            performance_data=adapt_data.performance_data
        )
        return adapted
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{lesson_id}")
async def get_lesson(
    lesson_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific lesson by ID."""
    lesson = LessonService.get_lesson(db, lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson


@router.get("/unit/{learning_unit_id}")
async def get_lessons_by_unit(
    learning_unit_id: int,
    db: Session = Depends(get_db)
):
    """Get all lessons for a learning unit."""
    lessons = LessonService.get_lessons_by_unit(db, learning_unit_id)
    return lessons


@router.put("/{lesson_id}")
async def update_lesson(
    lesson_id: int,
    lesson_update: LessonUpdate,
    db: Session = Depends(get_db)
):
    """Update lesson content or metadata."""
    lesson = LessonService.update_lesson(
        db=db,
        lesson_id=lesson_id,
        content=lesson_update.content,
        metadata=lesson_update.metadata
    )
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson


@router.delete("/{lesson_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_lesson(
    lesson_id: int,
    db: Session = Depends(get_db)
):
    """Delete a lesson."""
    success = LessonService.delete_lesson(db, lesson_id)
    if not success:
        raise HTTPException(status_code=404, detail="Lesson not found")
