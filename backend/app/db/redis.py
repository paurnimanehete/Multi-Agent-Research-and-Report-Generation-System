import redis.asyncio as redis
from app.core.config import settings
from loguru import logger

class InMemoryRedis:
    def __init__(self):
        self.storage = {}

    async def ping(self):
        return True

    async def hset(self, key: str, mapping: dict):
        if key not in self.storage:
            self.storage[key] = {}
        # Convert all keys and values to string to mimic redis behavior
        self.storage[key].update({str(k): str(v) for k, v in mapping.items()})
        return len(mapping)

    async def hgetall(self, key: str):
        return self.storage.get(key, {})

    async def keys(self, pattern: str):
        if pattern.endswith("*"):
            prefix = pattern[:-1]
            return [k for k in self.storage.keys() if k.startswith(prefix)]
        return [k for k in self.storage.keys() if k == pattern]

    async def delete(self, key: str):
        if key in self.storage:
            del self.storage[key]
            return 1
        return 0

    async def close(self):
        pass

class RedisClient:
    def __init__(self):
        self.redis = None
        self.is_mock = False

    async def connect(self):
        try:
            self.redis = await redis.from_url(settings.REDIS_URL, decode_responses=True)
            await self.redis.ping()
            self.is_mock = False
            logger.info("Connected to Redis")
        except Exception as e:
            logger.warning(f"Failed to connect to Redis at {settings.REDIS_URL}: {e}")
            logger.info("Falling back to InMemoryRedis for local development/offline execution")
            self.redis = InMemoryRedis()
            self.is_mock = True

    async def disconnect(self):
        if self.redis:
            await self.redis.close()
            logger.info("Disconnected from Redis")

    async def set_task_status(self, task_id: str, status: str, data: dict = None):
        payload = {"status": status}
        if data:
            payload.update(data)
        await self.redis.hset(f"task:{task_id}", mapping=payload)

    async def get_task_status(self, task_id: str):
        data = await self.redis.hgetall(f"task:{task_id}")
        if data:
            return data
            
        # Fallback to SQLite DB if not found in Redis (e.g. server reloaded in offline mode)
        try:
            from app.db.database import engine
            from app.db.models import Report, ReportVersion
            from sqlmodel import Session, select
            import json

            with Session(engine) as session:
                statement = select(Report).where(Report.task_id == task_id)
                report = session.exec(statement).first()
                if report:
                    # Find latest version
                    v_statement = select(ReportVersion).where(ReportVersion.report_id == report.id).order_by(ReportVersion.version_number.desc())
                    version = session.exec(v_statement).first()
                    if version:
                        sections = version.sections or {}
                        total_words = sum(len(str(v).split()) for v in sections.values())
                        return {
                            "status": "completed",
                            "query": report.query,
                            "report": "Restored from database",
                            "report_sections": json.dumps(sections),
                            "citations": ",".join(version.citations or []),
                            "confidence_scores": json.dumps(version.confidence_scores or {}),
                            "logs": "Restored from persistent SQLite database storage.",
                            "total_word_count": str(total_words),
                            "inline_citation_index": "[]",
                            "word_counts": json.dumps({k: len(str(v).split()) for k, v in sections.items()}),
                            "agent_trace": "{}"
                        }
        except Exception as e:
            logger.error(f"Failed to fetch task from SQLite fallback: {e}")
        return {}

    async def list_tasks(self):
        keys = await self.redis.keys("task:*")
        tasks = []
        task_ids = set()
        for key in keys:
            task_id = key.split(":")[-1]
            data = await self.redis.hgetall(key)
            tasks.append({
                "task_id": task_id,
                "status": data.get("status", "unknown"),
                "query": data.get("query", ""),
                "iteration_count": data.get("iteration_count", "0"),
            })
            task_ids.add(task_id)
            
        # Fallback to SQLite to list completed tasks not in active Redis memory
        try:
            from app.db.database import engine
            from app.db.models import Report
            from sqlmodel import Session, select

            with Session(engine) as session:
                statement = select(Report)
                db_reports = session.exec(statement).all()
                for report in db_reports:
                    if report.task_id not in task_ids:
                        tasks.append({
                            "task_id": report.task_id,
                            "status": "completed",
                            "query": report.query,
                            "iteration_count": str(report.current_version),
                        })
        except Exception as e:
            logger.error(f"Failed to list tasks from SQLite fallback: {e}")
            
        return tasks

    async def delete_task(self, task_id: str):
        deleted = 0
        if self.redis:
            deleted = await self.redis.delete(f"task:{task_id}")
            
        try:
            from app.db.database import engine
            from app.db.models import Report, ReportVersion
            from sqlmodel import Session, select

            with Session(engine) as session:
                statement = select(Report).where(Report.task_id == task_id)
                report = session.exec(statement).first()
                if report:
                    # Delete versions first
                    v_statement = select(ReportVersion).where(ReportVersion.report_id == report.id)
                    versions = session.exec(v_statement).all()
                    for v in versions:
                        session.delete(v)
                    session.delete(report)
                    session.commit()
                    deleted = 1
        except Exception as e:
            logger.error(f"Failed to delete task from SQLite: {e}")
            
        return deleted

redis_client = RedisClient()
