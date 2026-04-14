"""Course management service."""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session

from app.models import Course, Module, LearningUnit, User
from app.llm.ollama_client import ollama_client, TaskType


class CourseService:
    """Service for course management operations."""
    
    @staticmethod
    async def create_course(
        db: Session,
        title: str,
        description: str,
        instructor_id: int,
        difficulty_level: str = "intermediate",
        estimated_duration_hours: int = 10
    ) -> Course:
        """Create a new course."""
        course = Course(
            title=title,
            description=description,
            instructor_id=instructor_id,
            skill_level=difficulty_level,
            goals=[],
            is_published=False,
        )
        db.add(course)
        db.commit()
        db.refresh(course)
        return course
    
    @staticmethod
    def get_course(db: Session, course_id: int) -> Optional[Course]:
        """Get course by ID."""
        return db.query(Course).filter(Course.id == course_id).first()
    
    @staticmethod
    def get_courses_by_instructor(db: Session, instructor_id: int) -> List[Course]:
        """Get all courses by instructor."""
        return db.query(Course).filter(Course.instructor_id == instructor_id).all()
    
    @staticmethod
    def get_all_courses(db: Session, skip: int = 0, limit: int = 100) -> List[Course]:
        """Get all courses with pagination."""
        return db.query(Course).offset(skip).limit(limit).all()
    
    @staticmethod
    def update_course(
        db: Session,
        course_id: int,
        updates: Dict[str, Any]
    ) -> Optional[Course]:
        """Update course details."""
        course = db.query(Course).filter(Course.id == course_id).first()
        if course:
            for key, value in updates.items():
                if key == "difficulty_level":
                    course.skill_level = value
                elif key == "estimated_duration_hours":
                    # Course model does not store total duration directly.
                    # Keep value in goals metadata for backward compatibility.
                    goals = course.goals or []
                    if isinstance(goals, list):
                        goals = [g for g in goals if not str(g).startswith("estimated_duration_hours:")]
                        goals.append(f"estimated_duration_hours:{value}")
                        course.goals = goals
                elif key == "status":
                    course.is_published = str(value).lower() == "published"
                elif hasattr(course, key):
                    setattr(course, key, value)
            db.commit()
            db.refresh(course)
        return course
    
    @staticmethod
    def delete_course(db: Session, course_id: int) -> bool:
        """Delete a course."""
        course = db.query(Course).filter(Course.id == course_id).first()
        if course:
            db.delete(course)
            db.commit()
            return True
        return False
    
    @staticmethod
    async def generate_course_outline(
        db: Session,
        course_id: int,
        num_modules: int = 5
    ) -> List[Dict[str, Any]]:
        """Generate course outline using LLM."""
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise ValueError("Course not found")

        existing_modules = db.query(Module).filter(Module.course_id == course_id).all()
        total_minutes = sum((m.estimated_duration or 0) for m in existing_modules)
        total_hours = round(total_minutes / 60, 2) if total_minutes else 10
        
        prompt = f"""Create a comprehensive course outline for: {course.title}

Description: {course.description}
Difficulty Level: {course.skill_level or 'intermediate'}
Total Duration: {total_hours} hours
Number of Modules: {num_modules}

For each module, provide:
1. Module title
2. Module description (2-3 sentences)
3. Learning objectives (3-5 objectives)
4. Estimated duration (hours)
5. Key topics covered
6. Suggested prerequisites

Format as a structured outline with clear module breakdown."""
        
        result = await ollama_client.generate(
            prompt=prompt,
            task_type=TaskType.CONCEPTUAL,
            temperature=0.7
        )
        
        if result["success"]:
            return {
                "course_id": course_id,
                "outline": result["response"],
                "model_used": result["model_used"]
            }
        else:
            raise Exception(f"Failed to generate outline: {result.get('error')}")


class ModuleService:
    """Service for module management operations."""
    
    @staticmethod
    def create_module(
        db: Session,
        course_id: int,
        title: str,
        description: str,
        sequence_order: int,
        duration_hours: float = 2.0
    ) -> Module:
        """Create a new module."""
        module = Module(
            course_id=course_id,
            title=title,
            description=description,
            order_index=sequence_order,
            estimated_duration=int(duration_hours * 60),
            mastery_level="intermediate",
        )
        db.add(module)
        db.commit()
        db.refresh(module)
        return module
    
    @staticmethod
    def get_module(db: Session, module_id: int) -> Optional[Module]:
        """Get module by ID."""
        return db.query(Module).filter(Module.id == module_id).first()
    
    @staticmethod
    def get_modules_by_course(db: Session, course_id: int) -> List[Module]:
        """Get all modules for a course, ordered by sequence."""
        return (
            db.query(Module)
            .filter(Module.course_id == course_id)
            .order_by(Module.order_index)
            .all()
        )
    
    @staticmethod
    def update_module(
        db: Session,
        module_id: int,
        updates: Dict[str, Any]
    ) -> Optional[Module]:
        """Update module details."""
        module = db.query(Module).filter(Module.id == module_id).first()
        if module:
            for key, value in updates.items():
                if key == "sequence_order":
                    module.order_index = value
                elif key == "duration_hours":
                    module.estimated_duration = int(float(value) * 60)
                elif hasattr(module, key):
                    setattr(module, key, value)
            db.commit()
            db.refresh(module)
        return module
    
    @staticmethod
    def delete_module(db: Session, module_id: int) -> bool:
        """Delete a module."""
        module = db.query(Module).filter(Module.id == module_id).first()
        if module:
            db.delete(module)
            db.commit()
            return True
        return False


class LearningUnitService:
    """Service for learning unit management."""
    
    @staticmethod
    def create_learning_unit(
        db: Session,
        module_id: int,
        title: str,
        objectives: List[str],
        sequence_order: int,
        unit_type: str = "lesson",
        difficulty_level: str = "intermediate",
        duration_minutes: int = 30
    ) -> LearningUnit:
        """Create a new learning unit."""
        complexity_map = {"beginner": 0.3, "intermediate": 0.6, "advanced": 0.85}
        unit = LearningUnit(
            module_id=module_id,
            title=title,
            description=f"Type: {unit_type}; Estimated duration: {duration_minutes} minutes",
            learning_outcomes=objectives,
            learner_objectives=objectives,
            learner_journey=[],
            prerequisites=[],
            complexity_level=complexity_map.get(difficulty_level, 0.6),
            order_index=sequence_order,
        )
        db.add(unit)
        db.commit()
        db.refresh(unit)
        return unit
    
    @staticmethod
    def get_learning_unit(db: Session, unit_id: int) -> Optional[LearningUnit]:
        """Get learning unit by ID."""
        return db.query(LearningUnit).filter(LearningUnit.id == unit_id).first()
    
    @staticmethod
    def get_units_by_module(db: Session, module_id: int) -> List[LearningUnit]:
        """Get all learning units for a module, ordered by sequence."""
        return (
            db.query(LearningUnit)
            .filter(LearningUnit.module_id == module_id)
            .order_by(LearningUnit.order_index)
            .all()
        )
    
    @staticmethod
    def update_learning_unit(
        db: Session,
        unit_id: int,
        updates: Dict[str, Any]
    ) -> Optional[LearningUnit]:
        """Update learning unit details."""
        unit = db.query(LearningUnit).filter(LearningUnit.id == unit_id).first()
        if unit:
            for key, value in updates.items():
                if key == "objectives" and isinstance(value, list):
                    unit.learning_outcomes = value
                    unit.learner_objectives = value
                elif key == "sequence_order":
                    unit.order_index = value
                elif key == "difficulty_level":
                    complexity_map = {"beginner": 0.3, "intermediate": 0.6, "advanced": 0.85}
                    unit.complexity_level = complexity_map.get(str(value), unit.complexity_level)
                elif key == "duration_minutes":
                    unit.description = f"{unit.description or ''}\nEstimated duration: {value} minutes".strip()
                elif hasattr(unit, key):
                    setattr(unit, key, value)
            db.commit()
            db.refresh(unit)
        return unit
    
    @staticmethod
    def delete_learning_unit(db: Session, unit_id: int) -> bool:
        """Delete a learning unit."""
        unit = db.query(LearningUnit).filter(LearningUnit.id == unit_id).first()
        if unit:
            db.delete(unit)
            db.commit()
            return True
        return False
