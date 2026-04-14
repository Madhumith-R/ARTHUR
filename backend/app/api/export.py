"""Export API endpoints for LMS integration."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
import os

from app.database import get_db
from app.models import Course, Module, LearningUnit, Lesson, Assessment
from app.exporters.lms_exporter import LMSExporter

router = APIRouter(prefix="/export", tags=["export"])


class ExportCourse(BaseModel):
    course_id: int
    output_dir: Optional[str] = "backend/exports"
    validate_jsx: bool = True
    create_zip: bool = True


# Endpoints
@router.post("/course")
async def export_course(
    export_data: ExportCourse,
    db: Session = Depends(get_db)
):
    """Export entire course to LMS format (Markdown + inline JSX)."""
    # Get course
    course = db.query(Course).filter(Course.id == export_data.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    # Get all modules
    modules = (
        db.query(Module)
        .filter(Module.course_id == export_data.course_id)
        .order_by(Module.order_index)
        .all()
    )
    
    if not modules:
        raise HTTPException(status_code=400, detail="Course has no modules")
    
    # Collect all learning units
    all_units = {}
    for module in modules:
        units = (
            db.query(LearningUnit)
            .filter(LearningUnit.module_id == module.id)
            .order_by(LearningUnit.order_index)
            .all()
        )
        all_units[module.id] = units
    
    # Collect all lessons
    all_lessons = {}
    for module_id, units in all_units.items():
        for unit in units:
            lessons = db.query(Lesson).filter(Lesson.learning_unit_id == unit.id).all()
            if lessons:
                all_lessons[unit.id] = lessons[0]  # Use the first/latest lesson
    
    # Collect all assessments
    all_assessments = {}
    for module_id, units in all_units.items():
        for unit in units:
            assessments = (
                db.query(Assessment)
                .filter(Assessment.learning_unit_id == unit.id)
                .all()
            )
            if assessments:
                all_assessments[unit.id] = assessments
    
    # Export course
    try:
        exports = LMSExporter.export_course(
            course=course,
            modules=modules,
            all_units=all_units,
            all_lessons=all_lessons,
            all_assessments=all_assessments,
            output_dir=export_data.output_dir
        )

        validation = None
        validation_report = None
        if export_data.validate_jsx:
            validation = LMSExporter.validate_exports(exports)
            report_path = os.path.join(
                export_data.output_dir,
                f"{LMSExporter.sanitize_filename(course.title)}-validation-report.md"
            )
            validation_report = LMSExporter.generate_validation_report(validation, report_path)

        zip_path = None
        if export_data.create_zip:
            zip_path = LMSExporter.package_for_lms(exports=exports, course=course)
        
        return {
            "success": True,
            "message": f"Exported {len(exports)} files for course: {course.title}",
            "files": list(exports.keys()),
            "output_directory": export_data.output_dir,
            "export_format": "Markdown + inline JSX (no const/let/var)",
            "validation": validation,
            "validation_report": validation_report,
            "zip_path": zip_path,
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


@router.get("/course/{course_id}/files")
async def list_exported_files(
    course_id: int,
    output_dir: str = "backend/exports",
    db: Session = Depends(get_db)
):
    """List all exported files for a course."""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    # Sanitize course title for filename matching
    course_slug = LMSExporter.sanitize_filename(course.title)
    
    if not os.path.exists(output_dir):
        return {"files": [], "message": "No exports found"}
    
    # Find files matching the course
    exported_files = []
    for filename in os.listdir(output_dir):
        if filename.startswith(course_slug) and filename.endswith('.jsx'):
            filepath = os.path.join(output_dir, filename)
            size = os.path.getsize(filepath)
            exported_files.append({
                "filename": filename,
                "filepath": filepath,
                "size_bytes": size,
                "size_kb": round(size / 1024, 2)
            })
    
    return {
        "course_title": course.title,
        "course_slug": course_slug,
        "files": exported_files,
        "total_files": len(exported_files)
    }


@router.get("/download/{filename}")
async def download_export(
    filename: str,
    output_dir: str = "backend/exports"
):
    """Download an exported file."""
    filepath = os.path.join(output_dir, filename)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="File not found")
    
    if not filename.endswith('.jsx'):
        raise HTTPException(status_code=400, detail="Invalid file type")
    
    return FileResponse(
        path=filepath,
        media_type="application/javascript",
        filename=filename
    )


@router.get("/artifact/{filename}")
async def download_artifact(
    filename: str,
    output_dir: str = "backend/exports"
):
    """Download generated export artifacts (zip/markdown/jsx)."""
    if not filename.endswith((".zip", ".md", ".jsx")):
        raise HTTPException(status_code=400, detail="Unsupported artifact type")

    filepath = os.path.join(output_dir, filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Artifact not found")

    media_type = "application/octet-stream"
    if filename.endswith(".md"):
        media_type = "text/markdown"
    elif filename.endswith(".jsx"):
        media_type = "application/javascript"
    elif filename.endswith(".zip"):
        media_type = "application/zip"

    return FileResponse(path=filepath, media_type=media_type, filename=filename)


@router.post("/lesson/{lesson_id}")
async def export_lesson(
    lesson_id: int,
    db: Session = Depends(get_db)
):
    """Export a single lesson to JSX format."""
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    
    unit = db.query(LearningUnit).filter(LearningUnit.id == lesson.learning_unit_id).first()
    if not unit:
        raise HTTPException(status_code=404, detail="Learning unit not found")
    
    try:
        jsx_content = LMSExporter.export_lesson(lesson, unit)
        
        return {
            "success": True,
            "lesson_id": lesson_id,
            "unit_title": unit.title,
            "jsx_content": jsx_content,
            "format": "inline JSX (no const/let/var)"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


@router.post("/assessment/{assessment_id}")
async def export_assessment(
    assessment_id: int,
    db: Session = Depends(get_db)
):
    """Export a single assessment to JSX format."""
    assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    
    unit = db.query(LearningUnit).filter(LearningUnit.id == assessment.learning_unit_id).first()
    if not unit:
        raise HTTPException(status_code=404, detail="Learning unit not found")
    
    try:
        jsx_content = LMSExporter.export_assessment(assessment, unit)
        
        return {
            "success": True,
            "assessment_id": assessment_id,
            "assessment_title": assessment.title,
            "jsx_content": jsx_content,
            "format": "inline JSX (no const/let/var)"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")
