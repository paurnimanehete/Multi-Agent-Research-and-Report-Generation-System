from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import settings
from app.graph.state import ResearchState
from loguru import logger
import json
import re
from typing import Dict, Any

class PlannerAgent:
    """
    PlannerAgent decomposes the main user research query into 5-7 distinct research questions (RQs).
    For each RQ, it creates alternative phrasings and expected source types to maximize Tavily search diversity.
    """
    @property
    def llm(self):
        from app.core.llm_provider import LLMProvider
        return LLMProvider.get_llm("planner", temperature=0, response_mime_type="application/json")

    def __init__(self):
        self.prompt = ChatPromptTemplate.from_template(
            "You are an expert Research Academic and System Architect. Your task is to analyze the user's research query "
            "and create a highly sophisticated, high-coverage research plan.\n\n"
            "User Query: {query}\n\n"
            "You MUST decompose this query into exactly 5 to 7 specific, highly distinct academic research sub-questions (RQs) that "
            "allow for a rigorous, journal-grade analysis of the subject.\n\n"
            "For each sub-question, you must also generate:\n"
            "1. 2 alternative phrasings optimized for semantic search variety.\n"
            "2. The expected source type where this info is most likely to be found. Choose strictly from: "
            "['academic paper', 'news', 'institutional report', 'statistics'].\n\n"
            "Also, extract 6-10 domain-specific keywords and suggest 3-4 thematic areas that are critical to the literature review of this topic.\n\n"
            "You MUST return a JSON object with the following schema:\n"
            "{{\n"
            "  \"main_query\": \"Original query string\",\n"
            "  \"research_questions\": [\"Detailed RQ1\", \"Detailed RQ2\", ...],\n"
            "  \"sub_queries\": [\n"
            "    {{\n"
            "      \"id\": \"sq1\",\n"
            "      \"primary\": \"RQ1 string\",\n"
            "      \"alternatives\": [\"Alternative phrasing 1\", \"Alternative phrasing 2\"],\n"
            "      \"expected_source_type\": \"academic paper\"\n"
            "    }},\n"
            "    ...\n"
            "  ],\n"
            "  \"domain_keywords\": [\"kw1\", \"kw2\", ...],\n"
            "  \"suggested_thematic_areas\": [\"theme1\", \"theme2\", ...]\n"
            "}}\n\n"
            "Ensure the output contains strictly valid JSON."
        )

    async def execute(self, state: ResearchState) -> Dict[str, Any]:
        """
        Executes the planning phase by decomposing the user query.

        Args:
            state (ResearchState): The shared graph state containing the user query.

        Returns:
            Dict[str, Any]: State updates including research_questions, thematic_areas, and agent_trace.

        Raises:
            Exception: If JSON parsing fails or model inference encounters issues.
        """
        logger.info(f"Executing Planner for query: {state['user_query']}")
        chain = self.prompt | self.llm
        
        try:
            response = await chain.ainvoke({"query": state["user_query"]})
            
            # Clean response and parse JSON
            content = response.content
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
            else:
                data = json.loads(content)
            
            research_questions = data.get("research_questions", [])
            thematic_areas = data.get("suggested_thematic_areas", [])
            sub_queries = data.get("sub_queries", [])
            domain_keywords = data.get("domain_keywords", [])
            
            logger.info(f"Planner successfully generated {len(research_questions)} sub-questions and {len(thematic_areas)} thematic areas.")
            
            # Build agent trace
            from datetime import datetime
            planner_trace = {
                "sub_queries_generated": len(sub_queries),
                "sub_queries": sub_queries,
                "thematic_areas": thematic_areas,
                "domain_keywords": domain_keywords,
                "timestamp": datetime.now().isoformat()
            }
            
            # We initialize agent trace
            agent_trace = state.get("agent_trace", {})
            agent_trace["planner"] = planner_trace
            
            return {
                "research_questions": research_questions,
                "thematic_areas": thematic_areas,
                "agent_trace": agent_trace,
                "execution_logs": [
                    f"Planner generated {len(research_questions)} academic research questions.",
                    f"Identified thematic areas for literature synthesis: {', '.join(thematic_areas)}."
                ]
            }
            
        except Exception as e:
            logger.error(f"Planner error: {e}")
            import traceback
            from datetime import datetime
            fallback_questions = [
                f"What are the primary dimensions of: {state['user_query']}?",
                f"What is the historical context and development of: {state['user_query']}?",
                f"What are the current challenges and limitations surrounding: {state['user_query']}?",
                f"What are the key methodologies used to study: {state['user_query']}?",
                f"What are the future directions and implications of: {state['user_query']}?"
            ]
            fallback_sub_queries = [
                {
                    "id": f"sq{idx+1}",
                    "primary": q,
                    "alternatives": [f"Overview of {q}", f"Analysis of {q}"],
                    "expected_source_type": "academic paper"
                }
                for idx, q in enumerate(fallback_questions)
            ]
            agent_trace = state.get("agent_trace", {})
            agent_trace["planner"] = {
                "sub_queries_generated": len(fallback_sub_queries),
                "sub_queries": fallback_sub_queries,
                "thematic_areas": ["General Synthesis", "Methodological Review", "Future Frameworks"],
                "domain_keywords": state["user_query"].split()[:5],
                "error": str(e),
                "traceback": traceback.format_exc(),
                "timestamp": datetime.now().isoformat()
            }
            return {
                "research_questions": fallback_questions,
                "thematic_areas": ["General Synthesis", "Methodological Review", "Future Frameworks"],
                "agent_trace": agent_trace,
                "execution_logs": [
                    f"Planner failed with error: {str(e)}.",
                    f"Initiated fallback planning sequence with {len(fallback_questions)} default research questions."
                ]
            }

planner_agent = PlannerAgent()
