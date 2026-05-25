from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import settings
import json
from loguru import logger
from typing import Dict, List

class ReportModificationAgent:
    @property
    def llm(self):
        from app.core.llm_provider import LLMProvider
        return LLMProvider.get_llm("report_modification_agent", temperature=0.1)

    def __init__(self):
        self.prompt = ChatPromptTemplate.from_template(
            "You are a Report Editing Expert. Your task is to modify a specific section of a research report "
            "based on the user's instruction while maintaining the context of the entire report.\n\n"
            "Full Report Context (for consistency):\n{context}\n\n"
            "Current Section ({section_name}):\n{section_content}\n\n"
            "User Instruction: {instruction}\n"
            "Intent: {intent}\n\n"
            "Rules:\n"
            "1. ONLY modify the requested section.\n"
            "2. Keep citations intact unless the user specifically asks to change them.\n"
            "3. Maintain the same formatting style (Markdown).\n"
            "4. Ensure factual correctness and consistency with the rest of the report.\n"
            "5. Do NOT hallucinate new data unless it's a stylistic change.\n\n"
            "Return ONLY the updated content for the {section_name} section."
        )

    async def modify_section(self, sections: Dict[str, str], section_name: str, instruction: str, intent: str):
        logger.info(f"Modifying section: {section_name}")
        
        # Prepare context (all sections except the one being modified)
        context = ""
        for name, content in sections.items():
            if name != section_name:
                context += f"### {name}\n{content}\n\n"
        
        section_content = sections.get(section_name, "")
        
        try:
            chain = self.prompt | self.llm
            response = await chain.ainvoke({
                "context": context,
                "section_name": section_name,
                "section_content": section_content,
                "instruction": instruction,
                "intent": intent
            })
            return response.content
        except Exception as e:
            logger.error(f"Failed to modify section {section_name}: {e}")
            return f"{section_content}\n\n*(Modification failed due to an error: {e}. Section preserved.)*"

report_modification_agent = ReportModificationAgent()
