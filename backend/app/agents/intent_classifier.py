from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import settings
import json
from loguru import logger

class IntentClassifierAgent:
    @property
    def llm(self):
        from app.core.llm_provider import LLMProvider
        return LLMProvider.get_llm("intent_classifier", temperature=0, response_mime_type="application/json")

    def __init__(self):
        self.prompt = ChatPromptTemplate.from_template(
            "You are an Intent Classifier for an AI Research Assistant. Your task is to analyze the user's request "
            "and classify it into one of the following categories:\n\n"
            "- summarization: Make content shorter, summarize sections\n"
            "- content_expansion: Add more detail, expand sections, add future scope\n"
            "- tone_modification: Change style (professional, academic, simple, Marathi, etc.)\n"
            "- citation_generation: Add references, citations, APA format\n"
            "- visualization: Generate charts, graphs, data visualization requests\n"
            "- grammar_enhancement: Fix grammar, improve flow, remove repeated points\n"
            "- structural_change: Move sections, add new sections, change headings\n\n"
            "User Request: {request}\n\n"
            "Return a JSON object with:\n"
            "- intent: The category name\n"
            "- target_sections: List of sections mentioned (e.g., ['introduction', 'methodology']) or ['all']\n"
            "- specific_instructions: Key details from the user request\n"
            "- language: Target language if mentioned (default: 'English')"
        )

    async def classify(self, request: str):
        logger.info(f"Classifying intent for: {request}")
        try:
            chain = self.prompt | self.llm
            response = await chain.ainvoke({"request": request})
            import re
            json_match = re.search(r'\{.*\}', response.content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            return json.loads(response.content)
        except Exception as e:
            logger.error(f"Failed to parse intent: {e}")
            return {
                "intent": "grammar_enhancement",
                "target_sections": ["all"],
                "specific_instructions": request,
                "language": "English"
            }

intent_classifier = IntentClassifierAgent()
