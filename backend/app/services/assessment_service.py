"""Assessment generation and management service."""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
import json

from app.models import Assessment, LearningUnit, Feedback
from app.llm.ollama_client import ollama_client, TaskType
from app.prompts.assessment_prompts import (
    create_assessment_prompt,
    ASSESSMENT_SYSTEM_PROMPT,
    FEEDBACK_GENERATION_PROMPT,
    RUBRIC_GENERATION_PROMPT,
    ADAPTIVE_ASSESSMENT_PROMPT
)


class AssessmentService:
    """Service for assessment generation and management."""
    
    @staticmethod
    async def generate_assessment(
        db: Session,
        learning_unit_id: int,
        bloom_level: str = "Apply",
        num_questions: int = 5,
        question_types: List[str] = None,
        difficulty: str = "intermediate"
    ) -> Assessment:
        """Generate assessment using LLM."""
        # Get learning unit details
        unit = db.query(LearningUnit).filter(LearningUnit.id == learning_unit_id).first()
        if not unit:
            raise ValueError("Learning unit not found")
        
        # Parse objectives
        objectives = unit.learning_outcomes or unit.learner_objectives or []
        if isinstance(objectives, str):
            objectives = [o.strip() for o in objectives.split(",") if o.strip()]
        
        # Default question types
        if question_types is None:
            question_types = ["multiple_choice", "short_answer"]
        
        # Create prompt
        prompt = create_assessment_prompt(
            topic=unit.title,
            objectives=objectives,
            bloom_level=bloom_level,
            num_questions=num_questions,
            question_types=question_types,
            difficulty=difficulty
        )
        
        # Generate assessment
        result = await ollama_client.generate(
            prompt=prompt,
            task_type=TaskType.ASSESSMENT,
            content_type=unit.title,
            system_prompt=ASSESSMENT_SYSTEM_PROMPT,
            temperature=0.6,  # Lower temp for more consistent assessments
            max_tokens=3000
        )
        
        if not result["success"]:
            raise Exception(f"Failed to generate assessment: {result.get('error')}")
        
        # Create assessment record
        parsed_questions: Any = result["response"]
        try:
            parsed_questions = json.loads(result["response"])
        except Exception:
            parsed_questions = [{"prompt": result["response"]}]

        difficulty_map = {"beginner": 0.3, "intermediate": 0.6, "advanced": 0.85}
        assessment = Assessment(
            learning_unit_id=learning_unit_id,
            assessment_type="quiz",
            title=f"{unit.title} - Assessment",
            questions=parsed_questions,
            bloom_levels=[bloom_level],
            difficulty_score=difficulty_map.get(difficulty, 0.6),
        )
        
        db.add(assessment)
        db.commit()
        db.refresh(assessment)
        
        return assessment
    
    @staticmethod
    async def generate_rubric(
        db: Session,
        assignment_description: str,
        objectives: List[str],
        total_points: int = 100,
        rubric_type: str = "analytic"
    ) -> Dict[str, Any]:
        """Generate assessment rubric."""
        prompt = RUBRIC_GENERATION_PROMPT.format(
            assignment_description=assignment_description,
            objectives="\n".join(f"- {obj}" for obj in objectives),
            rubric_type=rubric_type,
            total_points=total_points
        )
        
        result = await ollama_client.generate(
            prompt=prompt,
            task_type=TaskType.ASSESSMENT,
            temperature=0.5,
            max_tokens=2000
        )
        
        if not result["success"]:
            raise Exception(f"Failed to generate rubric: {result.get('error')}")
        
        return {
            "rubric": result["response"],
            "rubric_type": rubric_type,
            "total_points": total_points,
            "model_used": result["model_used"]
        }
    
    @staticmethod
    async def generate_feedback(
        db: Session,
        learner_id: int,
        assessment_id: int,
        question: str,
        learner_response: str,
        correct_answer: str,
        question_type: str = "short_answer"
    ) -> Feedback:
        """Generate personalized feedback for learner response."""
        prompt = FEEDBACK_GENERATION_PROMPT.format(
            question=question,
            learner_response=learner_response,
            correct_answer=correct_answer,
            question_type=question_type
        )
        
        result = await ollama_client.generate(
            prompt=prompt,
            task_type=TaskType.ASSESSMENT,
            temperature=0.7,
            max_tokens=500
        )
        
        if not result["success"]:
            raise Exception(f"Failed to generate feedback: {result.get('error')}")
        
        # Determine if answer is correct (simple comparison for now)
        is_correct = learner_response.strip().lower() == correct_answer.strip().lower()
        
        # Create feedback record
        assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
        lesson_id = None
        if assessment and assessment.learning_unit_id:
            from app.models import Lesson

            lesson = db.query(Lesson).filter(Lesson.learning_unit_id == assessment.learning_unit_id).first()
            if lesson:
                lesson_id = lesson.id

        if lesson_id is None:
            raise ValueError("No lesson found to attach feedback")

        score = 5 if is_correct else 2
        feedback = Feedback(
            lesson_id=lesson_id,
            user_id=learner_id,
            rating=score,
            comments=result["response"],
            confusion_points=[] if is_correct else ["Needs further review"],
            clarity_rating=score,
            depth_preference="maintain",
        )
        
        db.add(feedback)
        db.commit()
        db.refresh(feedback)
        
        return feedback
    
    @staticmethod
    def get_assessment(db: Session, assessment_id: int) -> Optional[Assessment]:
        """Get assessment by ID."""
        return db.query(Assessment).filter(Assessment.id == assessment_id).first()
    
    @staticmethod
    def get_assessments_by_unit(db: Session, learning_unit_id: int) -> List[Assessment]:
        """Get all assessments for a learning unit."""
        return db.query(Assessment).filter(Assessment.learning_unit_id == learning_unit_id).all()
    
    @staticmethod
    def update_assessment(
        db: Session,
        assessment_id: int,
        updates: Dict[str, Any]
    ) -> Optional[Assessment]:
        """Update assessment details."""
        assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
        if assessment:
            for key, value in updates.items():
                if hasattr(assessment, key):
                    setattr(assessment, key, value)
            db.commit()
            db.refresh(assessment)
        return assessment
    
    @staticmethod
    def delete_assessment(db: Session, assessment_id: int) -> bool:
        """Delete an assessment."""
        assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
        if assessment:
            db.delete(assessment)
            db.commit()
            return True
        return False
    
    @staticmethod
    def get_feedback(db: Session, feedback_id: int) -> Optional[Feedback]:
        """Get feedback by ID."""
        return db.query(Feedback).filter(Feedback.id == feedback_id).first()
    
    @staticmethod
    def get_feedback_by_learner(
        db: Session,
        learner_id: int,
        assessment_id: Optional[int] = None
    ) -> List[Feedback]:
        """Get feedback for a learner, optionally filtered by assessment."""
        query = db.query(Feedback).filter(Feedback.user_id == learner_id)
        # Assessment linkage is indirect in current schema via lesson -> learning_unit.
        return query.all()
