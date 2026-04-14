"""Bloom's taxonomy API endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.blooms_taxonomy_service import BloomsTaxonomyService


router = APIRouter(prefix="/blooms", tags=["blooms"])


class ObjectiveClassifyPayload(BaseModel):
    objective: str
    context: str = ""


class ObjectivesClassifyPayload(BaseModel):
    objectives: list[str]
    context: str = ""


class BalancedAssessmentPayload(BaseModel):
    topic: str
    total_questions: int = 10
    difficulty: str = "intermediate"
    emphasis: str = "balanced"


@router.post("/classify")
async def classify_objective(payload: ObjectiveClassifyPayload):
    """Classify a single learning objective into Bloom level."""
    result = await BloomsTaxonomyService.classify_learning_objective(
        objective=payload.objective,
        context=payload.context,
    )
    return result


@router.post("/classify-multiple")
async def classify_multiple_objectives(payload: ObjectivesClassifyPayload):
    """Classify multiple objectives and provide distribution analysis."""
    result = await BloomsTaxonomyService.classify_multiple_objectives(
        objectives=payload.objectives,
        context=payload.context,
    )
    return result


@router.post("/balanced-assessment")
async def create_balanced_assessment(payload: BalancedAssessmentPayload):
    """Create balanced question profile across Bloom levels."""
    try:
        result = await BloomsTaxonomyService.create_balanced_assessment(
            topic=payload.topic,
            total_questions=payload.total_questions,
            difficulty=payload.difficulty,
            emphasis=payload.emphasis,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/course/{course_id}/depth")
async def analyze_course_cognitive_depth(course_id: int, db: Session = Depends(get_db)):
    """Analyze cognitive depth of a course."""
    try:
        result = await BloomsTaxonomyService.analyze_course_cognitive_depth(db, course_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
