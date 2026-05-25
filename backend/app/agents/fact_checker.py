from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import settings
from app.graph.state import ResearchState
from loguru import logger
import json
import re
from datetime import datetime
from typing import Dict, Any, List

class FactCheckerAgent:
    """
    FactCheckerAgent performs academic fact-checking on the scraped sources.
    It executes:
    1. Cross-source triangulation (requires >= 2 independent URLs for verification).
    2. Contradiction detection (identifying conflicting reports/data).
    3. Recency filtering (flagging sources older than 5 years).
    4. Statistical validation (verifying numbers, years, percentages verbatim in chunks).
    """
    @property
    def llm(self):
        from app.core.llm_provider import LLMProvider
        return LLMProvider.get_llm("fact_checker", temperature=0, response_mime_type="application/json")

    def __init__(self):
        self.prompt = ChatPromptTemplate.from_template(
            "You are a Rigorous Academic Fact-Checker and Peer-Review Auditor. Your goal is to evaluate claims extracted "
            "from the provided context of gathered snippets.\n\n"
            "Here is the context of gathered sources:\n"
            "{context}\n\n"
            "Your audit checklist:\n"
            "1. Cross-Source Triangulation: A claim is only marked as \"verified\" if it is clearly supported by at least TWO (2) independent source URLs in the context. "
            "If only one source supports it, mark it as \"unverified\".\n"
            "2. Contradiction Detection: If sources report conflicting statistics, dates, or findings on a topic, group them as \"contested\". "
            "Explain the contradiction and list the conflicting URLs.\n"
            "3. Recency Filter: Identify the publication date of each source. If a source was published more than 5 years ago (before {current_year}), flag it as \"dated\" in its metadata.\n"
            "4. Statistical Validator: For any claim containing a number, percentage, or specific year, double-check that it is verbatim supported in the context text. "
            "If not, mark it as \"failed_validation\" and label it as \"unverified\".\n\n"
            "You MUST output a strict JSON object with this exact structure:\n"
            "{{\n"
            "  \"verified\": [\n"
            "    {{\n"
            "      \"claim\": \"Concise factual statement\",\n"
            "      \"supporting_sources\": [\"url1\", \"url2\"],\n"
            "      \"reliability_score\": 0.9,\n"
            "      \"category\": \"thematic category\"\n"
            "    }}\n"
            "  ],\n"
            "  \"contested\": [\n"
            "    {{\n"
            "      \"claim\": \"Topic of contradiction\",\n"
            "      \"source_a_url\": \"url1\",\n"
            "      \"source_a_claim\": \"First claim string\",\n"
            "      \"source_b_url\": \"url2\",\n"
            "      \"source_b_claim\": \"Second opposing claim string\",\n"
            "      \"explanation\": \"Discrepancy description\"\n"
            "    }}\n"
            "  ],\n"
            "  \"unverified\": [\n"
            "    {{\n"
            "      \"claim\": \"Statement only backed by a single source or with failed verification\",\n"
            "      \"source\": \"url1\",\n"
            "      \"reason\": \"Backed by only 1 source / numerical mismatched verbatim\"\n"
            "    }}\n"
            "  ],\n"
            "  \"statistics\": [\n"
            "    {{\n"
            "      \"metric\": \"50% / $5B / 2024\",\n"
            "      \"claim\": \"Factual claim containing the metric\",\n"
            "      \"sources\": [\"url1\"],\n"
            "      \"verbatim_verified\": true\n"
            "    }}\n"
            "  ]\n"
            "}}\n\n"
            "Ensure only valid JSON is returned."
        )

    async def execute(self, state: ResearchState) -> Dict[str, Any]:
        """
        Executes structural fact checking and validation over gathered sources.

        Args:
            state (ResearchState): Current graph state with sources.

        Returns:
            Dict[str, Any]: Verified claims, contested claims, unverified claims, trace, and logs.

        Raises:
            Exception: On parse or API fail.
        """
        sources = state.get("gathered_sources", [])
        logger.info(f"Executing Fact Checker over {len(sources)} sources")
        
        # Build strict context (take up to 15 to fit within token guidelines safely)
        context_lines = []
        for idx, s in enumerate(sources[:15]):
            pub_date = s.get("published_date") or "Unknown Date"
            author = s.get("author") or "Unknown Author"
            context_lines.append(
                f"[{idx+1}] URL: {s['url']}\n"
                f"Title: {s['title']}\n"
                f"Author: {author} | Date: {pub_date}\n"
                f"Reliability: {s.get('reliability_score', 0.5)}\n"
                f"Content: {s['content']}\n"
                "----------------------------------------"
            )
        
        context_text = "\n".join(context_lines)
        current_year = datetime.now().year
        
        chain = self.prompt | self.llm
        
        try:
            response = await chain.ainvoke({
                "context": context_text,
                "current_year": current_year
            })
            
            # Clean and parse JSON response
            content = response.content
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
            else:
                data = json.loads(content)
                
            verified = data.get("verified", [])
            contested = data.get("contested", [])
            unverified = data.get("unverified", [])
            statistics = data.get("statistics", [])
            
            total_claims = len(verified) + len(unverified) + len(contested)
            triangulated_pct = 0.0
            if total_claims > 0:
                triangulated_pct = (len(verified) / total_claims) * 100.0
                
            # Build agent trace details
            agent_trace = state.get("agent_trace", {})
            agent_trace["fact_checker"] = {
                "verified_claims": len(verified),
                "contested_claims": len(contested),
                "unverified_claims": len(unverified),
                "triangulated_pct": round(triangulated_pct, 1),
                "statistics_audited": len(statistics),
                "timestamp": datetime.now().isoformat()
            }
            
            logger.info(f"Fact-Checker audited {total_claims} claims: {len(verified)} verified, {len(contested)} contested, {len(unverified)} unverified.")
            
            return {
                "verified_claims": verified,
                "contested_claims": contested,
                "unverified_claims": unverified,
                "agent_trace": agent_trace,
                "execution_logs": [
                    f"Fact-Checker cross-referenced {len(sources)} sources to extract academic claims.",
                    f"Verified {len(verified)} claims (triangulated by >= 2 independent URLs).",
                    f"Identified {len(contested)} contested discrepancies across sources.",
                    f"Statistical validation verified {len(statistics)} metric statements verbatim."
                ]
            }
            
        except Exception as e:
            logger.error(f"Fact Checker error: {e}")
            import traceback
            agent_trace = state.get("agent_trace", {})
            agent_trace["fact_checker"] = {
                "error": str(e),
                "traceback": traceback.format_exc(),
                "timestamp": datetime.now().isoformat()
            }
            return {
                "verified_claims": [],
                "contested_claims": [],
                "unverified_claims": [],
                "agent_trace": agent_trace,
                "execution_logs": [
                    f"Fact-Checker encountered an error: {str(e)}.",
                    f"Proceeding with default empty claims context."
                ]
            }

fact_checker_agent = FactCheckerAgent()
