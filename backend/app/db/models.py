from typing import Optional, List, Dict
from sqlmodel import Field, SQLModel, Column, JSON
from datetime import datetime
import uuid

class Report(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    task_id: str = Field(index=True, unique=True)
    query: str
    current_version: int = 1
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ReportVersion(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    report_id: str = Field(foreign_key="report.id")
    version_number: int
    sections: Dict[str, str] = Field(default={}, sa_column=Column(JSON))
    citations: List[str] = Field(default=[], sa_column=Column(JSON))
    confidence_scores: Dict[str, float] = Field(default={}, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    author: str = "AI"

class ChatMessage(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    task_id: str = Field(index=True)
    role: str # user, assistant
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    msg_metadata: Optional[Dict] = Field(default={}, sa_column=Column(JSON))
