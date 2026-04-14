"""Mindmap generation API endpoints."""
from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.models import LearningUnit
from app.services.content_generators import MindmapService


router = APIRouter(prefix="/mindmaps", tags=["mindmaps"])


class MindmapGenerateRequest(BaseModel):
    learning_unit_id: int
    depth: int = 3
    style: str = "hierarchical"


def _normalize_to_list(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item) for item in value if str(item).strip()]
    if isinstance(value, str):
        return [item.strip() for item in value.split(",") if item.strip()]
    return []


@router.post("/generate")
async def generate_mindmap(
    request: MindmapGenerateRequest,
    db: Session = Depends(get_db),
):
    """Generate a mindmap for a learning unit."""
    unit = db.query(LearningUnit).filter(LearningUnit.id == request.learning_unit_id).first()
    if not unit:
        raise HTTPException(status_code=404, detail="Learning unit not found")

    # Support both legacy and newer model fields.
    subtopics = _normalize_to_list(getattr(unit, "learning_outcomes", None))
    if not subtopics:
        subtopics = _normalize_to_list(getattr(unit, "objectives", None))

    result = await MindmapService.generate_mindmap(
        topic=unit.title,
        subtopics=subtopics,
        depth=request.depth,
        style=request.style,
    )

    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error", "Mindmap generation failed"))

    return result
