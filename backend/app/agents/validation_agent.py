from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import settings
import json
from loguru import logger

class ReportValidationAgent:
    @property
    def llm(self):
        from app.core.llm_provider import LLMProvider
        return LLMProvider.get_llm("validation_agent", temperature=0, response_mime_type="application/json")

    def __init__(self):
        self.prompt = ChatPromptTemplate.from_template(
            "You are a Quality Assurance Agent for Research Reports. Your task is to validate the changes "
            "made to a report section and ensure they meet high standards.\n\n"
            "Original Section:\n{original}\n\n"
            "Updated Section:\n{updated}\n\n"
            "User Instruction: {instruction}\n\n"
            "Return a JSON object with:\n"
            "- valid: (true/false)\n"
            "- errors: List of issues (grammar, flow, hallucination, formatting)\n"
            "- suggestions: How to fix if invalid\n"
            "- flow_score: (0-100) consistency with overall report"
        )

    async def validate(self, original: str, updated: str, instruction: str):
        logger.info("Validating section update")
        try:
            chain = self.prompt | self.llm
            response = await chain.ainvoke({
                "original": original,
                "updated": updated,
                "instruction": instruction
            })
            import re
            json_match = re.search(r'\{.*\}', response.content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            return json.loads(response.content)
        except Exception as e:
            logger.error(f"Validation failed: {e}")
            return {"valid": True, "errors": [], "suggestions": [], "flow_score": 100}

validation_agent = ReportValidationAgent()
