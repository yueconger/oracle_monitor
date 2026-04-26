from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from backend.database import search_objects, get_object_columns, get_annotations, add_annotation, update_annotation

router = APIRouter(prefix="/api/dict", tags=["Data Dictionary"])

class AnnotationCreate(BaseModel):
    owner: str
    object_name: str
    object_type: str = "TABLE"
    annotation: str
    tags: Optional[str] = ""

class AnnotationUpdate(BaseModel):
    annotation: str
    tags: Optional[str] = ""

@router.get("/search")
async def search(q: str = ""):
    return search_objects(q)

@router.get("/{owner}/{object_name}")
async def object_detail(owner: str, object_name: str):
    columns = get_object_columns(owner, object_name)
    annotations = get_annotations(owner, object_name)
    return {"columns": columns, "annotations": annotations}

@router.post("/annotation")
async def create_annotation(data: AnnotationCreate):
    add_annotation(data.dict())
    return {"status": "ok"}

@router.put("/annotation/{annotation_id}")
async def update_annotation_api(annotation_id: int, data: AnnotationUpdate):
    update_annotation(annotation_id, data.dict())
    return {"status": "ok"}
