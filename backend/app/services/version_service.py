from typing import Dict, List, Optional
from app.db.database import engine
from app.db.models import Report, ReportVersion, ChatMessage
from sqlmodel import Session, select
from loguru import logger
import json

class VersionService:
    def create_new_version(self, task_id: str, sections: Dict[str, str], author: str = "AI"):
        with Session(engine) as session:
            # Find report
            statement = select(Report).where(Report.task_id == task_id)
            report = session.exec(statement).first()
            if not report:
                logger.error(f"Report not found for task_id: {task_id}")
                return None
            
            # Create new version
            new_version_number = report.current_version + 1
            version = ReportVersion(
                report_id=report.id,
                version_number=new_version_number,
                sections=sections,
                author=author
            )
            
            # Update report
            report.current_version = new_version_number
            
            session.add(version)
            session.add(report)
            session.commit()
            session.refresh(version)
            return version

    def get_version_history(self, task_id: str):
        with Session(engine) as session:
            statement = select(Report).where(Report.task_id == task_id)
            report = session.exec(statement).first()
            if not report:
                return []
            
            statement = select(ReportVersion).where(ReportVersion.report_id == report.id).order_by(ReportVersion.version_number.desc())
            versions = session.exec(statement).all()
            return versions

    def get_version(self, version_id: str):
        with Session(engine) as session:
            statement = select(ReportVersion).where(ReportVersion.id == version_id)
            return session.exec(statement).first()

    def add_chat_message(self, task_id: str, role: str, content: str, metadata: Optional[Dict] = None):
        with Session(engine) as session:
            msg = ChatMessage(task_id=task_id, role=role, content=content, msg_metadata=metadata or {})
            session.add(msg)
            session.commit()
            return msg

    def get_chat_history(self, task_id: str):
        with Session(engine) as session:
            statement = select(ChatMessage).where(ChatMessage.task_id == task_id).order_by(ChatMessage.timestamp.asc())
            return session.exec(statement).all()

version_service = VersionService()
