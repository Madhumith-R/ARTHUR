"""Course API endpoints."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.services.course_service import CourseService, ModuleService, LearningUnitService
from app.models import Course, Module, LearningUnit

router = APIRouter(prefix="/courses", tags=["courses"])


# Pydantic schemas
class CourseCreate(BaseModel):
    title: str
    description: str
    instructor_id: int
    difficulty_level: str = "intermediate"
    estimated_duration_hours: int = 10


class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    difficulty_level: Optional[str] = None
    estimated_duration_hours: Optional[int] = None
    status: Optional[str] = None


class ModuleCreate(BaseModel):
    course_id: int
    title: str
    description: str
    sequence_order: int
    duration_hours: float = 2.0


class ModuleUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    sequence_order: Optional[int] = None
    duration_hours: Optional[float] = None


class LearningUnitCreate(BaseModel):
    module_id: int
    title: str
    objectives: List[str]
    sequence_order: int
    unit_type: str = "lesson"
    difficulty_level: str = "intermediate"
    duration_minutes: int = 30


class LearningUnitUpdate(BaseModel):
    title: Optional[str] = None
    objectives: Optional[List[str]] = None
    sequence_order: Optional[int] = None
    unit_type: Optional[str] = None
    difficulty_level: Optional[str] = None
    duration_minutes: Optional[int] = None


# Course endpoints
@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_course(
    course: CourseCreate,
    db: Session = Depends(get_db)
):
    """Create a new course."""
    new_course = await CourseService.create_course(
        db=db,
        title=course.title,
        description=course.description,
        instructor_id=course.instructor_id,
        difficulty_level=course.difficulty_level,
        estimated_duration_hours=course.estimated_duration_hours
    )
    return new_course


@router.get("/")
async def get_courses(
    skip: int = 0,
    limit: int = 100,
    instructor_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Get all courses with optional filtering."""
    if instructor_id:
        courses = CourseService.get_courses_by_instructor(db, instructor_id)
    else:
        courses = CourseService.get_all_courses(db, skip, limit)
    return courses


@router.get("/{course_id}")
async def get_course(
    course_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific course by ID."""
    course = CourseService.get_course(db, course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


@router.put("/{course_id}")
async def update_course(
    course_id: int,
    course_update: CourseUpdate,
    db: Session = Depends(get_db)
):
    """Update a course."""
    updates = course_update.dict(exclude_unset=True)
    course = CourseService.update_course(db, course_id, updates)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_course(
    course_id: int,
    db: Session = Depends(get_db)
):
    """Delete a course."""
    success = CourseService.delete_course(db, course_id)
    if not success:
        raise HTTPException(status_code=404, detail="Course not found")


@router.post("/{course_id}/outline")
async def generate_course_outline(
    course_id: int,
    num_modules: int = 5,
    db: Session = Depends(get_db)
):
    """Generate course outline using LLM."""
    try:
        outline = await CourseService.generate_course_outline(db, course_id, num_modules)
        return outline
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Module endpoints
@router.post("/modules", status_code=status.HTTP_201_CREATED)
async def create_module(
    module: ModuleCreate,
    db: Session = Depends(get_db)
):
    """Create a new module."""
    new_module = ModuleService.create_module(
        db=db,
        course_id=module.course_id,
        title=module.title,
        description=module.description,
        sequence_order=module.sequence_order,
        duration_hours=module.duration_hours
    )
    return new_module


@router.get("/{course_id}/modules")
async def get_course_modules(
    course_id: int,
    db: Session = Depends(get_db)
):
    """Get all modules for a course."""
    modules = ModuleService.get_modules_by_course(db, course_id)
    return modules


@router.get("/modules/{module_id}")
async def get_module(
    module_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific module by ID."""
    module = ModuleService.get_module(db, module_id)
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")
    return module


@router.put("/modules/{module_id}")
async def update_module(
    module_id: int,
    module_update: ModuleUpdate,
    db: Session = Depends(get_db)
):
    """Update a module."""
    updates = module_update.dict(exclude_unset=True)
    module = ModuleService.update_module(db, module_id, updates)
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")
    return module


@router.delete("/modules/{module_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_module(
    module_id: int,
    db: Session = Depends(get_db)
):
    """Delete a module."""
    success = ModuleService.delete_module(db, module_id)
    if not success:
        raise HTTPException(status_code=404, detail="Module not found")


# Learning Unit endpoints
@router.post("/learning-units", status_code=status.HTTP_201_CREATED)
async def create_learning_unit(
    unit: LearningUnitCreate,
    db: Session = Depends(get_db)
):
    """Create a new learning unit."""
    new_unit = LearningUnitService.create_learning_unit(
        db=db,
        module_id=unit.module_id,
        title=unit.title,
        objectives=unit.objectives,
        sequence_order=unit.sequence_order,
        unit_type=unit.unit_type,
        difficulty_level=unit.difficulty_level,
        duration_minutes=unit.duration_minutes
    )
    return new_unit


@router.get("/modules/{module_id}/learning-units")
async def get_module_learning_units(
    module_id: int,
    db: Session = Depends(get_db)
):
    """Get all learning units for a module."""
    units = LearningUnitService.get_units_by_module(db, module_id)
    return units


@router.get("/learning-units/{unit_id}")
async def get_learning_unit(
    unit_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific learning unit by ID."""
    unit = LearningUnitService.get_learning_unit(db, unit_id)
    if not unit:
        raise HTTPException(status_code=404, detail="Learning unit not found")
    return unit


@router.put("/learning-units/{unit_id}")
async def update_learning_unit(
    unit_id: int,
    unit_update: LearningUnitUpdate,
    db: Session = Depends(get_db)
):
    """Update a learning unit."""
    updates = unit_update.dict(exclude_unset=True)
    unit = LearningUnitService.update_learning_unit(db, unit_id, updates)
    if not unit:
        raise HTTPException(status_code=404, detail="Learning unit not found")
    return unit


@router.delete("/learning-units/{unit_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_learning_unit(
    unit_id: int,
    db: Session = Depends(get_db)
):
    """Delete a learning unit."""
    success = LearningUnitService.delete_learning_unit(db, unit_id)
    if not success:
        raise HTTPException(status_code=404, detail="Learning unit not found")
