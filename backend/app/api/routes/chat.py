from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict
from app.services.version_service import version_service
from app.agents.intent_classifier import intent_classifier
from app.agents.report_modification_agent import report_modification_agent
from app.agents.validation_agent import validation_agent
from app.services.pdf_service import pdf_service
from app.services.citation_service import citation_service
from app.services.docx_service import docx_service
from app.db.redis import redis_client
import json
import os

router = APIRouter()

class ChatRequest(BaseModel):
    task_id: str
    message: str

@router.post("/edit-report")
async def edit_report(request: ChatRequest):
    # 1. Get current report state from Redis (or DB)
    data = await redis_client.get_task_status(request.task_id)
    if not data:
        raise HTTPException(status_code=404, detail="Task not found")
    
    current_sections = json.loads(data.get("report_sections", "{}"))
    
    # Save user message
    version_service.add_chat_message(request.task_id, "user", request.message)
    
    # 2. Intent Detection
    intent_data = await intent_classifier.classify(request.message)
    intent = intent_data.get("intent")
    target_sections = intent_data.get("target_sections", ["all"])
    
    if "all" in target_sections:
        target_sections = list(current_sections.keys())
        if 'title' in target_sections: target_sections.remove('title')

    # 3. Modification
    updated_sections = current_sections.copy()
    modifications_made = []
    
    for section_name in target_sections:
        if section_name in current_sections:
            original_content = current_sections[section_name]
            updated_content = await report_modification_agent.modify_section(
                current_sections, section_name, request.message, intent
            )
            
            # 4. Validation
            validation = await validation_agent.validate(original_content, updated_content, request.message)
            if validation.get("valid"):
                updated_sections[section_name] = updated_content
                modifications_made.append(section_name)
            else:
                modifications_made.append(f"{section_name} (Failed Validation: {', '.join(validation.get('errors', []))})")

    # 5. Save new version
    if modifications_made:
        new_version = version_service.create_new_version(request.task_id, updated_sections)
        
        # Update Redis for current state
        await redis_client.set_task_status(request.task_id, "completed", {
            "report_sections": json.dumps(updated_sections),
            "report": "Updated via chat" # Full report could be regenerated here too
        })
        
        response_msg = f"I've updated the following sections: {', '.join(modifications_made)}."
    else:
        response_msg = "I couldn't identify specific sections to update or the changes didn't pass validation."

    version_service.add_chat_message(request.task_id, "assistant", response_msg, metadata=intent_data)
    
    return {
        "message": response_msg,
        "intent": intent,
        "sections_modified": modifications_made,
        "version_number": new_version.version_number if modifications_made else None
    }

@router.get("/history/{task_id}")
async def get_chat_history(task_id: str):
    return version_service.get_chat_history(task_id)

@router.get("/versions/{task_id}")
async def get_versions(task_id: str):
    return version_service.get_version_history(task_id)

@router.get("/download-pdf/{task_id}")
async def download_pdf(
    task_id: str,
    format: str = "journal",
    citation_style: str = "apa7",
    include_appendices: bool = True,
    include_agent_trace: bool = True
):
    data = await redis_client.get_task_status(task_id)
    if not data:
        raise HTTPException(status_code=404, detail="Task not found")
    
    sections = json.loads(data.get("report_sections", "{}"))
    inline_index = json.loads(data.get("inline_citation_index", "[]"))
    
    # Process sections: Inject Style Citations & dynamic bibliography references list
    formatted_sections = {}
    for k, text in sections.items():
        formatted_sections[k] = citation_service.inject_inline_citations(text, inline_index, citation_style)
        
    # Dynamically generate styled references bibliography list
    formatted_sections["references"] = citation_service.build_reference_list(inline_index, citation_style)
    
    # Toggle Appendices
    if not include_appendices and "appendices" in formatted_sections:
        del formatted_sections["appendices"]
    elif "appendices" in formatted_sections and not include_agent_trace:
        # Strip out trace subsection
        parts = formatted_sections["appendices"].split("## Appendix C:")
        formatted_sections["appendices"] = parts[0]
        
    file_path = f"reports/report_{task_id}.pdf"
    os.makedirs("reports", exist_ok=True)
    
    pdf_service.compile_pdf(formatted_sections, file_path, citation_style)
    
    from fastapi.responses import FileResponse
    return FileResponse(
        file_path, 
        media_type="application/pdf", 
        filename=f"Report_{task_id}.pdf",
        headers={"Content-Disposition": f"attachment; filename=Report_{task_id}.pdf"}
    )

@router.get("/download-docx/{task_id}")
async def download_docx(
    task_id: str,
    citation_style: str = "apa7",
    include_appendices: bool = True,
    include_agent_trace: bool = True
):
    data = await redis_client.get_task_status(task_id)
    if not data:
        raise HTTPException(status_code=404, detail="Task not found")
        
    sections = json.loads(data.get("report_sections", "{}"))
    inline_index = json.loads(data.get("inline_citation_index", "[]"))
    
    # Process sections: Inject Style Citations & references list
    formatted_sections = {}
    for k, text in sections.items():
        formatted_sections[k] = citation_service.inject_inline_citations(text, inline_index, citation_style)
        
    formatted_sections["references"] = citation_service.build_reference_list(inline_index, citation_style)
    
    # Toggle Appendices
    if not include_appendices and "appendices" in formatted_sections:
        del formatted_sections["appendices"]
    elif "appendices" in formatted_sections and not include_agent_trace:
        parts = formatted_sections["appendices"].split("## Appendix C:")
        formatted_sections["appendices"] = parts[0]
        
    file_path = f"reports/report_{task_id}.docx"
    os.makedirs("reports", exist_ok=True)
    
    docx_service.compile_docx(formatted_sections, file_path)
    
    from fastapi.responses import FileResponse
    return FileResponse(
        file_path, 
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", 
        filename=f"Report_{task_id}.docx",
        headers={"Content-Disposition": f"attachment; filename=Report_{task_id}.docx"}
    )
