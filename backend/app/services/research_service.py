import uuid
from app.graph.workflow import research_graph
from app.db.redis import redis_client
from loguru import logger
import asyncio
import json

class ResearchService:
    """
    ResearchService manages task spawning, background graph execution flow,
    pre-flight checks, and caching advanced telemetry fields in Redis and SQLite.
    """
    async def start_research(self, query: str, target_word_count: int = 7500, citation_style: str = "apa7", report_type: str = "academic"):
        """
        Spawns a new research workflow mission.
        """
        task_id = str(uuid.uuid4())
        
        # Initialize state in Redis
        await redis_client.set_task_status(task_id, "started", {
            "query": query,
            "iteration_count": 0,
            "logs": "Research task initialized"
        })
        
        # Start background execution
        asyncio.create_task(self._run_research(task_id, query, target_word_count, citation_style, report_type))
        
        return task_id

    async def _run_research(self, task_id: str, query: str, target_word_count: int, citation_style: str, report_type: str):
        """Runs the LangGraph research DAG background pipeline and caches intermediates."""
        initial_state = {
            "user_query": query,
            "research_questions": [],
            "gathered_sources": [],
            "verified_claims": [],
            "contested_claims": [],
            "unverified_claims": [],
            "draft_report": "",
            "final_report": "",
            "report_sections": {},
            "citations": [],
            "confidence_scores": {},
            "critic_feedback": "",
            "iteration_count": 0,
            "execution_logs": [f"Starting research for: {query}"],
            "task_status": "processing",
            "task_id": task_id,
            
            # Advanced Academic Fields
            "word_counts": {},
            "total_word_count": 0,
            "citation_map": {},
            "inline_citation_index": [],
            "tables": [],
            "thematic_areas": [],
            "source_reliability_scores": {},
            "agent_trace": {},
            "report_type": report_type,
            "target_word_count": target_word_count,
            "citation_style": citation_style,
            "critic_scores_history": [],
            "section_generation_order": []
        }
        
        try:
            # 0. Pre-flight Health Check
            from app.services.health_service import health_service
            health = await health_service.get_system_health()
            if health["status"] == "degraded":
                error_msg = f"Cannot start research: System degraded. {health['services']}"
                logger.error(error_msg)
                await redis_client.set_task_status(task_id, "failed", {"error": error_msg})
                return

            # Execute LangGraph
            final_state = initial_state
            async for output in research_graph.astream(initial_state):
                # Update status in Redis for each step
                for node_name, state_update in output.items():
                    logger.debug(f"Node {node_name} completed for task {task_id}")
                    # Merge logs and update status
                    current_status = await redis_client.get_task_status(task_id)
                    logs = current_status.get("logs", "") + "\n" + "\n".join(state_update.get("execution_logs", []))
                    
                    # Update final_state for persistence later
                    final_state.update(state_update)

                    # Safely load JSON structures
                    current_sections = json.loads(current_status.get("report_sections", "{}"))
                    current_word_counts = json.loads(current_status.get("word_counts", "{}"))
                    current_citation_map = json.loads(current_status.get("citation_map", "{}"))
                    current_inline_index = json.loads(current_status.get("inline_citation_index", "[]"))
                    current_scores = json.loads(current_status.get("confidence_scores", "{}"))
                    current_trace = json.loads(current_status.get("agent_trace", "{}"))

                    await redis_client.set_task_status(task_id, state_update.get("task_status", "processing"), {
                        "logs": logs,
                        "iteration_count": str(state_update.get("iteration_count", current_status.get("iteration_count", 0))),
                        "report": state_update.get("final_report", current_status.get("report", "")),
                        "report_sections": json.dumps(state_update.get("report_sections", current_sections)),
                        "citations": ",".join(state_update.get("citations", current_status.get("citations", "").split(",") if current_status.get("citations") else [])),
                        "confidence_scores": json.dumps(state_update.get("confidence_scores", current_scores)),
                        
                        # Add advanced academic metrics
                        "word_counts": json.dumps(state_update.get("word_counts", current_word_counts)),
                        "total_word_count": str(state_update.get("total_word_count", current_status.get("total_word_count", "0"))),
                        "citation_map": json.dumps(state_update.get("citation_map", current_citation_map)),
                        "inline_citation_index": json.dumps(state_update.get("inline_citation_index", current_inline_index)),
                        "agent_trace": json.dumps(state_update.get("agent_trace", current_trace))
                    })

            await redis_client.set_task_status(task_id, "completed")
            
            # Save to SQL DB
            from app.db.database import engine
            from app.db.models import Report, ReportVersion
            from sqlmodel import Session
            
            with Session(engine) as session:
                report = Report(task_id=task_id, query=query)
                session.add(report)
                session.commit()
                session.refresh(report)
                
                version = ReportVersion(
                    report_id=report.id,
                    version_number=1,
                    sections=final_state.get("report_sections", {}),
                    citations=final_state.get("citations", []),
                    confidence_scores=final_state.get("confidence_scores", {})
                )
                session.add(version)
                session.commit()

            logger.info(f"Research task {task_id} completed successfully and saved to DB")
            
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            logger.error(f"Error in research task {task_id}:\n{error_trace}")
            await redis_client.set_task_status(task_id, "failed", {"error": str(e), "trace": error_trace})

research_service = ResearchService()
