from pydantic import BaseModel
from typing import List, Optional


class Segment(BaseModel):
    id: str
    index: int
    source: str
    target: str
    style: str
    approved: bool = False


class DocumentResponse(BaseModel):
    id: str
    filename: str
    segments: List[Segment]


class TranslateRequest(BaseModel):
    document_id: str
    segment_ids: Optional[List[str]] = None  # If None, translate all


class UpdateSegmentRequest(BaseModel):
    target: str
    approved: bool = False


class ExportRequest(BaseModel):
    document_id: str
    format: str = "translated"  # "translated" or "bilingual"
