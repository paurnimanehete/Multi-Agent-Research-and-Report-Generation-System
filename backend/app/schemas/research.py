from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class ResearchRequest(BaseModel):
    query: str = Field(..., example="What are the recent breakthroughs in room-temperature superconductivity?")
    target_word_count: Optional[int] = 7500
    citation_style: Optional[str] = "apa7"
    report_type: Optional[str] = "academic"

class ResearchResponse(BaseModel):
    task_id: str
    status: str

class ResearchStatus(BaseModel):
    task_id: str
    status: str
    iteration_count: int
    execution_logs: List[str]

class FinalReport(BaseModel):
    task_id: str
    query: str
    report: str  # Full markdown for backward compatibility
    sections: Dict[str, str]  # Structured sections
    citations: List[str]
    confidence_scores: Dict[str, float]
    version: int = 1
    word_counts: Optional[Dict[str, int]] = None
    total_word_count: Optional[int] = None
    citation_map: Optional[Dict[str, str]] = None
    inline_citation_index: Optional[List[Dict[str, Any]]] = None
    agent_trace: Optional[Dict[str, Any]] = None

class ReportVersion(BaseModel):
    version_id: str
    task_id: str
    version_number: int
    sections: Dict[str, str]
    created_at: datetime
    author: str = "AI"

class ChatMessage(BaseModel):
    id: str
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime
    metadata: Optional[Dict] = None
