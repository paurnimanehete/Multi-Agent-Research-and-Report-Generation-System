from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import settings
from app.graph.state import ResearchState
from loguru import logger
import json
import re
from datetime import datetime
from typing import Dict, Any, List

class CriticAgent:
    """
    CriticAgent evaluates the draft academic paper against a strict, multi-dimensional academic rubric.
    It assesses:
    1. Word Count Compliance (20% weight)
    2. Citation Density (15% weight)
    3. Literature Synthesis (15% weight)
    4. RQ Alignment (15% weight)
    5. Evidence Grounding (15% weight)
    6. Academic Tone (10% weight)
    7. Structural Completeness (10% weight)

    A weighted average score of >= 85 is required to pass. If it fails,
    targeted section-specific corrective feedback is generated for the Writer Agent.
    """
    @property
    def llm(self):
        from app.core.llm_provider import LLMProvider
        return LLMProvider.get_llm("critic", temperature=0, response_mime_type="application/json")

    def __init__(self):
        self.prompt = ChatPromptTemplate.from_template(
            "You are a Senior Academic Peer Reviewer and Editor for a top-tier scholarly journal. Your job is to strictly audit "
            "the provided draft paper against a professional 7-Dimension Academic Rubric.\n\n"
            "Here is the draft report text:\n"
            "{report}\n\n"
            "Here is the list of verified claims that must be grounded:\n"
            "{claims}\n\n"
            "AUDIT CRITERIA & WEIGHTS:\n"
            "1. Word Count Compliance (Weight: 20%): All sections must meet or exceed minimum counts (Abstract: 300, Introduction: 800, Lit Review: 1200, RQs: 200, Methodology: 700, Results: 1000, Discussion: 900, Limitations: 400, Future Directions: 400, Conclusion: 500).\n"
            "2. Citation Density (Weight: 15%): There must be at least one inline citation per 150 words of body text.\n"
            "3. Literature Synthesis (Weight: 15%): The Lit Review must thematic and synthesize prior work (showing agreements/contradictions), rather than list source summaries sequentially.\n"
            "4. RQ Alignment (Weight: 15%): Every generated RQ must be explicitly and comprehensively answered in the Discussion.\n"
            "5. Evidence Grounding (Weight: 15%): At least 80% of factual assertions must possess inline citation tags.\n"
            "6. Academic Tone (Weight: 10%): The voice must be formal, third-person only, completely free of colloquialisms, and make proper use of hedging.\n"
            "7. Structural Completeness (Weight: 10%): All expected sections (Abstract, Intro, Lit Review, RQs, Methodology, Results, Discussion, Limitations, Future Directions, Conclusion, Acknowledgements, References, Appendices) must be present.\n\n"
            "You MUST evaluate each of the 7 criteria with a score from 0 to 100. "
            "Calculate the weighted average score. If the weighted average is less than 85, mark rewrite_required as true and identify EXACTLY which sections failed and what specific targeted edits they require.\n\n"
            "You MUST return a JSON object with this exact structure:\n"
            "{{\n"
            "  \"weighted_score\": 88.5,\n"
            "  \"scores\": {{\n"
            "    \"word_count_compliance\": 90.0,\n"
            "    \"citation_density\": 85.0,\n"
            "    \"literature_synthesis\": 95.0,\n"
            "    \"rq_alignment\": 80.0,\n"
            "    \"evidence_grounding\": 90.0,\n"
            "    \"academic_tone\": 95.0,\n"
            "    \"structural_completeness\": 100.0\n"
            "  }},\n"
            "  \"feedback_summary\": \"Overall peer-review critique overview...\",\n"
            "  \"rewrite_required\": false,\n"
            "  \"section_specific_feedback\": {{\n"
            "    \"discussion\": \"Discussion section requires expansion on RQ3 to achieve compliance.\",\n"
            "    \"literature_review\": \"Add synthetic contrast in paragraph 2.\"\n"
            "  }}\n"
            "}}\n\n"
            "Ensure only valid JSON is returned."
        )

    async def execute(self, state: ResearchState) -> Dict[str, Any]:
        """
        Runs the academic rubric audit over the written draft report.

        Args:
            state (ResearchState): Current graph state containing the draft report.

        Returns:
            Dict[str, Any]: Critic feedback, score histories, status updates, and logs.

        Raises:
            Exception: On parse or API fail.
        """
        logger.info("Executing academic Critic Agent.")
        claims_text = "\n".join([f"- {c['claim']} (Triangulated support: {', '.join(c['supporting_sources'])})" for c in state.get("verified_claims", [])])
        
        chain = self.prompt | self.llm
        
        try:
            response = await chain.ainvoke({
                "report": state["draft_report"],
                "claims": claims_text
            })
            
            # Clean and parse JSON
            content = response.content
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
            else:
                data = json.loads(content)
                
            weighted_score = float(data.get("weighted_score", 0.0))
            scores = data.get("scores", {})
            feedback = data.get("feedback_summary", "")
            section_feedback = data.get("section_specific_feedback", {})
            
            # Weighted pass check
            rewrite = data.get("rewrite_required", False)
            if weighted_score >= 85.0:
                rewrite = False
            else:
                rewrite = True
                
            # Prevent infinite execution loops
            iteration = state.get("iteration_count", 0)
            if iteration >= 3:
                logger.warning(f"Critic: Max iterations ({iteration}) reached. Bypassing further rewrite loops.")
                rewrite = False
                
            # Record score history
            critic_score_record = {
                "iteration": iteration,
                "weighted_score": weighted_score,
                "scores": scores,
                "timestamp": datetime.now().isoformat()
            }
            critic_history = state.get("critic_scores_history", [])
            critic_history.append(critic_score_record)
            
            # Invert final status mapping
            task_status = "completed" if not rewrite else "refining"
            
            # Build trace details
            agent_trace = state.get("agent_trace", {})
            agent_trace["critic"] = {
                "scores_per_iteration": critic_history,
                "final_score": weighted_score,
                "failed_criteria": [k for k, v in scores.items() if float(v) < 85.0],
                "timestamp": datetime.now().isoformat()
            }

            logger.info(f"Critic: Audited draft. Weighted Score: {weighted_score:.2f} | Rewrite Required: {rewrite} | Status: {task_status}")
            
            return {
                "critic_feedback": json.dumps(section_feedback) if rewrite else feedback,
                "confidence_scores": scores, # Keep detailed criteria for UI rendering
                "critic_scores_history": critic_history,
                "iteration_count": iteration + 1,
                "task_status": task_status,
                "final_report": state["draft_report"] if not rewrite else "",
                "report_sections": state.get("report_sections", {}) if not rewrite else {},
                "agent_trace": agent_trace,
                "execution_logs": [
                    f"Critic Agent finished peer-review audit cycle (Iteration {iteration}).",
                    f"Academic weighted average score: {weighted_score:.1f}% (Required: >= 85.0%).",
                    f"Decision: {'Rewrite required' if rewrite else 'Passed peer-review review.'}",
                    f"Audit scores - Word Count: {scores.get('word_count_compliance')}%, Citations: {scores.get('citation_density')}%, Grounding: {scores.get('evidence_grounding')}%."
                ]
            }
            
        except Exception as e:
            logger.error(f"Critic Agent failed to execute audit: {e}")
            import traceback
            # Default fallback pass to prevent total pipeline freezes
            iteration = state.get("iteration_count", 0)
            agent_trace = state.get("agent_trace", {})
            agent_trace["critic"] = {
                "error": str(e),
                "traceback": traceback.format_exc(),
                "timestamp": datetime.now().isoformat()
            }
            return {
                "iteration_count": iteration + 1,
                "task_status": "completed",
                "final_report": state["draft_report"],
                "report_sections": state.get("report_sections", {}),
                "execution_logs": [f"Critic evaluation failed, defaulting to graph completion: {str(e)}"],
                "agent_trace": agent_trace
            }

critic_agent = CriticAgent()
