"""Assessment API endpoints."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.services.assessment_service import AssessmentService

router = APIRouter(prefix="/assessments", tags=["assessments"])


# Pydantic schemas
class AssessmentGenerate(BaseModel):
    learning_unit_id: int
    bloom_level: str = "Apply"
    num_questions: int = 5
    question_types: Optional[List[str]] = None
    difficulty: str = "intermediate"


class RubricGenerate(BaseModel):
    assignment_description: str
    objectives: List[str]
    total_points: int = 100
    rubric_type: str = "analytic"


class FeedbackGenerate(BaseModel):
    learner_id: int
    assessment_id: int
    question: str
    learner_response: str
    correct_answer: str
    question_type: str = "short_answer"


class AssessmentUpdate(BaseModel):
    title: Optional[str] = None
    instructions: Optional[str] = None
    questions_data: Optional[str] = None
    passing_score: Optional[float] = None
    time_limit_minutes: Optional[int] = None


# Endpoints
@router.post("/generate", status_code=status.HTTP_201_CREATED)
async def generate_assessment(
    assessment_data: AssessmentGenerate,
    db: Session = Depends(get_db)
):
    """Generate an assessment using LLM."""
    try:
        assessment = await AssessmentService.generate_assessment(
            db=db,
            learning_unit_id=assessment_data.learning_unit_id,
            bloom_level=assessment_data.bloom_level,
            num_questions=assessment_data.num_questions,
            question_types=assessment_data.question_types,
            difficulty=assessment_data.difficulty
        )
        return assessment
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/rubric")
async def generate_rubric(
    rubric_data: RubricGenerate,
    db: Session = Depends(get_db)
):
    """Generate assessment rubric using LLM."""
    try:
        rubric = await AssessmentService.generate_rubric(
            db=db,
            assignment_description=rubric_data.assignment_description,
            objectives=rubric_data.objectives,
            total_points=rubric_data.total_points,
            rubric_type=rubric_data.rubric_type
        )
        return rubric
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/feedback", status_code=status.HTTP_201_CREATED)
async def generate_feedback(
    feedback_data: FeedbackGenerate,
    db: Session = Depends(get_db)
):
    """Generate personalized feedback for learner response."""
    try:
        feedback = await AssessmentService.generate_feedback(
            db=db,
            learner_id=feedback_data.learner_id,
            assessment_id=feedback_data.assessment_id,
            question=feedback_data.question,
            learner_response=feedback_data.learner_response,
            correct_answer=feedback_data.correct_answer,
            question_type=feedback_data.question_type
        )
        return feedback
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{assessment_id}")
async def get_assessment(
    assessment_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific assessment by ID."""
    assessment = AssessmentService.get_assessment(db, assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return assessment


@router.get("/unit/{learning_unit_id}")
async def get_assessments_by_unit(
    learning_unit_id: int,
    db: Session = Depends(get_db)
):
    """Get all assessments for a learning unit."""
    assessments = AssessmentService.get_assessments_by_unit(db, learning_unit_id)
    return assessments


@router.put("/{assessment_id}")
async def update_assessment(
    assessment_id: int,
    assessment_update: AssessmentUpdate,
    db: Session = Depends(get_db)
):
    """Update assessment details."""
    updates = assessment_update.dict(exclude_unset=True)
    assessment = AssessmentService.update_assessment(db, assessment_id, updates)
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return assessment


@router.delete("/{assessment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_assessment(
    assessment_id: int,
    db: Session = Depends(get_db)
):
    """Delete an assessment."""
    success = AssessmentService.delete_assessment(db, assessment_id)
    if not success:
        raise HTTPException(status_code=404, detail="Assessment not found")


@router.get("/feedback/{feedback_id}")
async def get_feedback(
    feedback_id: int,
    db: Session = Depends(get_db)
):
    """Get feedback by ID."""
    feedback = AssessmentService.get_feedback(db, feedback_id)
    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found")
    return feedback


@router.get("/learner/{learner_id}/feedback")
async def get_learner_feedback(
    learner_id: int,
    assessment_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Get all feedback for a learner, optionally filtered by assessment."""
    feedback_list = AssessmentService.get_feedback_by_learner(
        db, learner_id, assessment_id
    )
    return feedback_list
