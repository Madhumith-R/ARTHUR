"""Adaptive learning API endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
import json

from app.database import get_db
from app.models import AdaptivePath, LearnerProfile, LearningUnit, Module
from app.services.adaptive_learning_service import AdaptiveLearningEngine


router = APIRouter(prefix="/adaptive", tags=["adaptive"])


class DifficultyAdjustPayload(BaseModel):
    learner_id: int
    current_unit_id: int
    performance_score: float


@router.get("/path/{user_id}/{course_id}")
async def get_adaptive_path(
    user_id: int,
    course_id: int,
    db: Session = Depends(get_db),
):
    """Generate and return a personalized adaptive path for a learner and course."""
    learner_profile = db.query(LearnerProfile).filter(LearnerProfile.user_id == user_id).first()
    if not learner_profile:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    existing_path = (
        db.query(AdaptivePath)
        .filter(AdaptivePath.learner_profile_id == learner_profile.id)
        .order_by(AdaptivePath.created_at.desc())
        .first()
    )

    path_record = existing_path
    if path_record is None:
        modules = (
            db.query(Module)
            .filter(Module.course_id == course_id)
            .order_by(Module.order_index.asc())
            .all()
        )

        unit_ids = []
        for module in modules:
            units = (
                db.query(LearningUnit)
                .filter(LearningUnit.module_id == module.id)
                .order_by(LearningUnit.order_index.asc())
                .all()
            )
            unit_ids.extend([u.id for u in units])

        if not unit_ids:
            raise HTTPException(status_code=404, detail="No learning units found for course")

        path_record = AdaptivePath(
            learner_profile_id=learner_profile.id,
            current_mastery={"overall": 0.0},
            recommended_next=unit_ids,
            difficulty_adjustments=[],
            spaced_repetition_schedule=[],
        )
        db.add(path_record)
        db.commit()
        db.refresh(path_record)

    try:
        recommended_next = (
            json.loads(path_record.recommended_next)
            if isinstance(path_record.recommended_next, str)
            else (path_record.recommended_next or [])
        )
    except Exception:
        recommended_next = path_record.recommended_next or []

    sequence = [
        {
            "order": index + 1,
            "learning_unit_id": unit_id,
            "recommended_approach": "practice",
        }
        for index, unit_id in enumerate(recommended_next)
    ]

    try:
        mastery = (
            json.loads(path_record.current_mastery)
            if isinstance(path_record.current_mastery, str)
            else (path_record.current_mastery or {})
        )
    except Exception:
        mastery = path_record.current_mastery or {}

    return {
        "id": path_record.id,
        "learner_id": user_id,
        "course_id": course_id,
        "path_sequence": sequence,
        "current_mastery": mastery,
        "recommended_next": recommended_next,
        "difficulty_adjustments": path_record.difficulty_adjustments or [],
        "spaced_repetition_schedule": path_record.spaced_repetition_schedule or [],
        "created_at": path_record.created_at,
    }


@router.post("/adjust-difficulty")
async def adjust_difficulty(
    payload: DifficultyAdjustPayload,
    db: Session = Depends(get_db),
):
    """Adjust next recommended difficulty based on learner performance."""
    try:
        result = await AdaptiveLearningEngine.adjust_difficulty(
            db=db,
            learner_id=payload.learner_id,
            current_unit_id=payload.current_unit_id,
            performance_score=payload.performance_score,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
