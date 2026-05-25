from fastapi import APIRouter, HTTPException
from app.schemas.research import ResearchRequest, ResearchResponse, ResearchStatus, FinalReport
from app.services.research_service import research_service
from app.db.redis import redis_client

router = APIRouter()

@router.post("/research", response_model=ResearchResponse)
async def start_research(request: ResearchRequest):
    task_id = await research_service.start_research(
        query=request.query,
        target_word_count=request.target_word_count,
        citation_style=request.citation_style,
        report_type=request.report_type
    )
    return {"task_id": task_id, "status": "started"}

@router.get("/tasks")
async def list_tasks():
    return await redis_client.list_tasks()

@router.get("/status/{task_id}", response_model=ResearchStatus)
async def get_status(task_id: str):
    data = await redis_client.get_task_status(task_id)
    if not data:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return {
        "task_id": task_id,
        "status": data.get("status", "unknown"),
        "iteration_count": int(data.get("iteration_count", 0)),
        "execution_logs": data.get("logs", "").split("\n")
    }

@router.get("/report/{task_id}", response_model=FinalReport)
async def get_report(task_id: str):
    data = await redis_client.get_task_status(task_id)
    if not data:
        raise HTTPException(status_code=404, detail="Task not found")
    
    if data.get("status") != "completed":
        raise HTTPException(status_code=400, detail="Report not ready")
    
    import json
    return {
        "task_id": task_id,
        "query": data.get("query", ""),
        "report": data.get("report", ""),
        "sections": json.loads(data.get("report_sections", "{}")),
        "citations": data.get("citations", "").split(",") if data.get("citations") else [],
        "confidence_scores": json.loads(data.get("confidence_scores", "{}")),
        "word_counts": json.loads(data.get("word_counts", "{}")) if data.get("word_counts") else None,
        "total_word_count": int(data.get("total_word_count")) if data.get("total_word_count") else None,
        "citation_map": json.loads(data.get("citation_map", "{}")) if data.get("citation_map") else None,
        "inline_citation_index": json.loads(data.get("inline_citation_index", "[]")) if data.get("inline_citation_index") else None,
        "agent_trace": json.loads(data.get("agent_trace", "{}")) if data.get("agent_trace") else None
    }

@router.delete("/tasks/{task_id}")
async def delete_task(task_id: str):
    deleted = await redis_client.delete_task(task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"message": "Task deleted successfully", "task_id": task_id}
