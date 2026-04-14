"""Analytics API endpoints."""
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.models import Assessment, AnalyticsResult, CognitiveLoadMetric, LearningUnit, Module


router = APIRouter(prefix="/analytics", tags=["analytics"])


class CourseAnalyticsResponse(BaseModel):
    course_id: int
    at_risk_count: int
    at_risk_learners: List[Dict[str, Any]]
    comparison: Optional[Dict[str, Any]] = None


@router.get("/course/{course_id}")
async def get_course_analytics(
    course_id: int,
    learner_id: int = 1,
    threshold_score: float = 50.0,
    db: Session = Depends(get_db),
):
    """Return a high-level analytics snapshot for a course."""
    course_results = (
        db.query(AnalyticsResult)
        .join(Assessment, AnalyticsResult.assessment_id == Assessment.id)
        .join(LearningUnit, Assessment.learning_unit_id == LearningUnit.id)
        .join(Module, LearningUnit.module_id == Module.id)
        .filter(Module.course_id == course_id)
        .all()
    )

    at_risk = []
    grouped: Dict[int, List[float]] = {}
    for result in course_results:
        score = result.performance_score if result.performance_score is not None else 0.0
        user_id = result.user_id or 0
        grouped.setdefault(user_id, []).append(score)
        if score < threshold_score:
            at_risk.append(
                {
                    "learner_id": user_id,
                    "assessment_id": result.assessment_id,
                    "score": score,
                    "weak_areas": result.weak_areas or [],
                    "created_at": result.created_at,
                }
            )

    learner_scores = grouped.get(learner_id, [])
    learner_average = (sum(learner_scores) / len(learner_scores)) if learner_scores else None

    all_scores = [score for scores in grouped.values() for score in scores]
    course_average = (sum(all_scores) / len(all_scores)) if all_scores else None
    comparison = {
        "learner_id": learner_id,
        "learner_average": round(learner_average, 2) if learner_average is not None else None,
        "course_average": round(course_average, 2) if course_average is not None else None,
        "total_learners": len(grouped),
    }

    return CourseAnalyticsResponse(
        course_id=course_id,
        at_risk_count=len(at_risk),
        at_risk_learners=at_risk,
        comparison=comparison,
    )


@router.get("/cognitive-load/{learning_unit_id}")
async def get_cognitive_load_metrics(
    learning_unit_id: int,
    db: Session = Depends(get_db),
):
    """Return cognitive load metrics for a learning unit."""
    metric = (
        db.query(CognitiveLoadMetric)
        .filter(CognitiveLoadMetric.learning_unit_id == learning_unit_id)
        .first()
    )

    if not metric:
        return {
            "learning_unit_id": learning_unit_id,
            "available": False,
            "message": "No cognitive load metrics found for this learning unit",
        }

    return {
        "learning_unit_id": learning_unit_id,
        "available": True,
        "complexity_score": metric.complexity_score,
        "abstraction_jumps": metric.abstraction_jumps,
        "recommended_split": metric.recommended_split,
        "mentor_led_recommended": metric.mentor_led_recommended,
        "pacing_suggestions": metric.pacing_suggestions,
        "created_at": metric.created_at,
    }
