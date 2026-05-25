from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import settings
from app.graph.state import ResearchState
from app.db.redis import redis_client
from loguru import logger
import asyncio
import json
import re
from datetime import datetime
from typing import Dict, Any, List

class WriterAgent:
    """
    WriterAgent generates the academic paper section-by-section.
    It supports:
    1. Core narrative sequential generation (Abstract, Intro, Lit Review, etc.)
    2. Concurrent generation of independent sections (Limitations, Future Directions, Acknowledgements)
    3. Resumability: Checks Redis state at start and bypasses already written sections.
    4. Structural compliance: Injects Markdown comparison tables and conceptual diagram ASCII figures.
    5. Academic style: Enforces formal third-person tone, hedging, and inline citations keys.
    """
    @property
    def llm(self):
        from app.core.llm_provider import LLMProvider
        return LLMProvider.get_llm("writer", temperature=0.2)

    def __init__(self):
        self.section_prompt = ChatPromptTemplate.from_template(
            "You are a Senior Academic Peer-Reviewer and Principal Researcher writing a publication-grade journal article.\n"
            "You MUST write strictly in **formal, third-person academic voice** and make extensive use of appropriate **academic hedging** (e.g. \"suggests\", \"appears to\", \"indicates\", \"the findings imply\").\n\n"
            "RESEARCH QUERY: {query}\n"
            "SECTION TO WRITE: {section_name}\n"
            "TARGET WORD COUNT: {min_words} words minimum\n\n"
            "CONTEXT FROM SCRAPED FACT-CHECKED DATA:\n"
            "{fact_context}\n\n"
            "PREVIOUSLY WRITTEN SECTIONS (for coherent flow and narrative continuity - DO NOT repeat this text, just use it to maintain flow):\n"
            "{previous_context}\n\n"
            "INSTRUCTIONS FOR {section_name}:\n"
            "{section_instructions}\n\n"
            "CITATION PROTOCOL:\n"
            "- You must ground all claims in the context. Every factual assertion must have an inline citation tag formatting exactly as: [CITATION:key]\n"
            "- Available Citation Keys matching the context:\n"
            "{citation_keys}\n\n"
            "Write the complete content for this section now, aiming to exceed {min_words} words. Do not wrap in JSON, just return raw Markdown content."
        )

    def _generate_citation_map(self, sources: List[Dict]) -> Dict[str, Dict]:
        """Generates standard alphanumeric keys for gathered sources, e.g., Smith2023."""
        citation_map = {}
        for idx, s in enumerate(sources):
            author = s.get("author") or "Unknown"
            if author == "Unknown":
                author_last = "Anon"
            else:
                # Get last name safely
                author_last = re.sub(r'[^a-zA-Z]', '', author.split()[-1]) or "Anon"
            
            year = "n.d."
            pub_date = s.get("published_date") or ""
            year_match = re.search(r'\d{4}', pub_date)
            if year_match:
                year = year_match.group()
            
            key = f"{author_last}{year}"
            # Deduplicate key
            base_key = key
            counter = 1
            while key in citation_map:
                key = f"{base_key}_{counter}"
                counter += 1
            citation_map[key] = s
        return citation_map

    def _count_words(self, text: str) -> int:
        """Utility to count words in a string, stripping markdown headers/syntax."""
        clean_text = re.sub(r'[#*`_\-\[\]\(\)]', ' ', text)
        return len(clean_text.split())

    async def execute(self, state: ResearchState) -> Dict[str, Any]:
        """
        Executes section-by-section paper writing with parallel optimization and resumability.

        Args:
            state (ResearchState): The current graph state containing sources.

        Returns:
            Dict[str, Any]: Updated state elements (sections, word counts, final report).

        Raises:
            Exception: On API failure or parse mismatch.
        """
        logger.info(f"Executing academic Writer Agent for query: {state['user_query']}")
        
        # 1. Setup Citations Map
        sources = state.get("gathered_sources", [])
        citation_map = self._generate_citation_map(sources)
        logger.info(f"Generated {len(citation_map)} unique academic citation keys.")
        
        citation_keys_str = "\n".join([f"- [CITATION:{k}]: URL: {s['url']} | Title: {s['title']} | Author: {s['author']}" for k, s in citation_map.items()])

        # 2. Check for Resumable Sections in Redis
        report_sections = {}
        try:
            current_status = await redis_client.get_task_status(state["task_id"])
            if current_status and current_status.get("report_sections"):
                report_sections = json.loads(current_status["report_sections"])
                logger.info(f"Resuming Writer: Found {len(report_sections)} sections already written in Redis.")
        except Exception as e:
            logger.warning(f"Failed to fetch resumable status from Redis: {e}")

        # 3. Academic Scaffold Definitions
        sections_config = {
            "title": {
                "min_words": 10,
                "instructions": "Generate a highly sophisticated, concise, and academic peer-reviewed style paper title for this research query. Do not include section headings, just return the title.",
                "dependent": True
            },
            "abstract": {
                "min_words": 300,
                "instructions": "Write a highly structured academic Abstract of 300-400 words under a single header. You MUST separate the content logically into distinct sentences focusing on: Background, Objective, Methods, Results, and Conclusion. Generate 6 to 10 domain-specific keywords at the very bottom of the abstract.",
                "dependent": True
            },
            "introduction": {
                "min_words": 800,
                "instructions": "Write the Introduction section (800-1000 words). Include academic context, a formal problem statement, identification of the research gap, significance of the study, and an overview of the paper structure. Ensure dense citations are present.",
                "dependent": True
            },
            "literature_review": {
                "min_words": 1200,
                "instructions": "Write the Literature Review (1200-1500 words). Synthesize prior work inside 3-4 thematic sub-themes. DO NOT summarize sources individually; compare, contrast, and synthesize agreements and contradictions across multiple sources per theme. Every paragraph must be heavily grounded in citations.",
                "dependent": True
            },
            "research_questions": {
                "min_words": 200,
                "instructions": "Write the Research Questions section (200-300 words). Formulate 3-5 numbered and highly specific Research Questions (RQs) that directly address the identified research gap in the literature.",
                "dependent": True
            },
            "methodology": {
                "min_words": 700,
                "instructions": "Write the Methodology section (700-900 words). Detail the research design, Tavily search strategy, inclusion/exclusion criteria for sources, vector store indexing, analytical synthesis frameworks, and ethical/methodological limitations.",
                "dependent": True
            },
            "results": {
                "min_words": 1000,
                "instructions": "Write the Results & Findings section (1000-1200 words). Present structured findings mapped directly to each numbered RQ. You MUST generate at least TWO (2) comparison Markdown tables inside this text: (Table 1: 'Comparison of Key Studies' containing fields: Author | Year | Focus | Method | Key Finding | Limitation; and Table 2: 'Thematic Summary of Evidence' containing fields: Theme | Supporting Sources | Contrary Sources | Consensus Level). In addition, write ONE (1) textual ASCII conceptual flow diagram representing the research results. Include contested claims (disagreements flagged by fact checker) inside a dedicated 'Contested Findings' subsection.",
                "dependent": True
            },
            "discussion": {
                "min_words": 900,
                "instructions": "Write the Discussion section (900-1100 words). Interpret the findings relative to the literature review. Detail theoretical implications, practical/managerial implications, and explicitly answer each RQ one-by-one. Support claims with references.",
                "dependent": True
            },
            "limitations": {
                "min_words": 400,
                "instructions": "Write the Limitations section (400-500 words). Honestly evaluate methodological limits, search data scope, generalizability bounds, and potential researcher selection biases.",
                "dependent": False
            },
            "future_research": {
                "min_words": 400,
                "instructions": "Write the Future Research Directions section (400-500 words). List 5 to 7 specific, actionable future research questions with academic justification for subsequent investigators.",
                "dependent": False
            },
            "conclusion": {
                "min_words": 500,
                "instructions": "Write the Conclusion section (500-600 words). Synthesize all core findings, restate key theoretical contributions, and make a final impactful scholarly statement.",
                "dependent": True
            },
            "acknowledgements": {
                "min_words": 100,
                "instructions": "Write an Acknowledgements section (100-150 words). Provide a formal scholarly placeholder acknowledging research peer reviewers, the multi-agent orchestration team, and institutional infrastructure backing.",
                "dependent": False
            }
        }

        # 4. Context Preparation
        verified = state.get("verified_claims", [])
        contested = state.get("contested_claims", [])
        unverified = state.get("unverified_claims", [])
        
        claims_context = "### VERIFIED CLAIMS (Triangulated by multiple independent sources):\n"
        claims_context += "\n".join([f"- {c['claim']} (Supporting: {', '.join(c['supporting_sources'])})" for c in verified])
        claims_context += "\n\n### CONTESTED / DISAGREEING FINDINGS:\n"
        claims_context += "\n".join([f"- Contradiction: {c['claim']}\n  - A: {c['source_a_claim']} (URL: {c['source_a_url']})\n  - B: {c['source_b_claim']} (URL: {c['source_b_url']})\n  - Discrepancy: {c['explanation']}" for c in contested])
        claims_context += "\n\n### UNVERIFIED CLAIMS:\n"
        claims_context += "\n".join([f"- Claim: {c['claim']} (Source: {c.get('source') or 'unknown'}) - Reason: {c.get('reason') or 'only 1 source'}" for c in unverified])

        # 5. Core Execution Loop: Sequential Dependent Sections
        dependent_keys = [k for k, v in sections_config.items() if v["dependent"]]
        for key in dependent_keys:
            if key in report_sections and len(report_sections[key]) > 100:
                logger.info(f"Writer: Bypassing '{key}' (already generated).")
                continue
                
            logger.info(f"Writer: Sequentially generating section '{key}'...")
            
            # Construct context of previous sections to ensure consistency
            prev_context_list = []
            for pk in dependent_keys:
                if pk == key:
                    break
                if pk in report_sections:
                    prev_context_list.append(f"--- SECTION: {pk} ---\n{report_sections[pk][:600]}...\n")
            previous_context = "\n".join(prev_context_list) if prev_context_list else "None (First Section)"

            try:
                response = await self.llm.ainvoke(
                    self.section_prompt.format(
                        query=state["user_query"],
                        section_name=key.upper(),
                        min_words=sections_config[key]["min_words"],
                        fact_context=claims_context,
                        previous_context=previous_context,
                        section_instructions=sections_config[key]["instructions"],
                        citation_keys=citation_keys_str
                    )
                )
                section_text = response.content
                report_sections[key] = section_text
                
                # Save state immediately to Redis to support intermediate resumability
                await redis_client.set_task_status(state["task_id"], "processing", {
                    "report_sections": json.dumps(report_sections)
                })
                logger.debug(f"Writer: Successfully generated '{key}' ({self._count_words(section_text)} words) and persisted in Redis.")
            except Exception as e:
                logger.error(f"Writer sequential generation error for '{key}': {e}")
                report_sections[key] = f"*(Fallback) Section '{key}' generation failed due to an error: {e}. Continuation with available data.*"
                await redis_client.set_task_status(state["task_id"], "processing", {
                    "report_sections": json.dumps(report_sections)
                })

        # 6. Parallel Optimization: Independent Sections
        independent_keys = [k for k, v in sections_config.items() if not v["dependent"]]
        
        async def generate_independent_section(key: str):
            if key in report_sections and len(report_sections[key]) > 100:
                logger.info(f"Writer (Parallel): Bypassing '{key}' (already generated).")
                return
            
            logger.info(f"Writer (Parallel): Spawning concurrent task for '{key}'...")
            try:
                response = await self.llm.ainvoke(
                    self.section_prompt.format(
                        query=state["user_query"],
                        section_name=key.upper(),
                        min_words=sections_config[key]["min_words"],
                        fact_context=claims_context,
                        previous_context="Parallelly independent section.",
                        section_instructions=sections_config[key]["instructions"],
                        citation_keys=citation_keys_str
                    )
                )
                report_sections[key] = response.content
                logger.debug(f"Writer (Parallel): Completed '{key}' ({self._count_words(response.content)} words).")
            except Exception as e:
                logger.error(f"Writer parallel task failed for '{key}': {e}")
                report_sections[key] = f"*(Fallback) Section '{key}' generation failed due to an error: {e}. Continuation with available data.*"

        parallel_tasks = [generate_independent_section(k) for k in independent_keys]
        await asyncio.gather(*parallel_tasks)

        # 7. Appendices Auto-Generation (Dynamic Compilation)
        if "appendices" not in report_sections:
            logger.info("Writer: Auto-generating Appendices...")
            planner_trace = state.get("agent_trace", {}).get("planner", {})
            appendix_text = (
                "# Appendices\n\n"
                "## Appendix A: Search Query Log\n"
                "The following semantic queries were executed via Tavily search api to ensure deep document retrieval:\n\n"
            )
            for idx, sq in enumerate(planner_trace.get("sub_queries", [])):
                appendix_text += f"- **RQ{idx+1} Primary Search**: \"{sq.get('primary')}\"\n"
                for alt_idx, alt in enumerate(sq.get("alternatives", [])):
                    appendix_text += f"  - Alternative {alt_idx+1}: \"{alt}\"\n"
            
            appendix_text += (
                "\n## Appendix B: Raw Source URLs & Grounding Reference\n"
                "A complete log of scraped web publications embedded inside persistent vector storage:\n\n"
            )
            for s in sources:
                appendix_text += f"- **[{s.get('author') or 'Anon'}]** *{s.get('title')}*. URL: {s['url']} | Reliability score: {s.get('reliability_score', 0.5)}\n"

            appendix_text += (
                "\n## Appendix C: Multi-Agent System Decision Trace\n"
                "Structural telemetry generated during graph execution showing state logs:\n\n"
            )
            for node, trace_data in state.get("agent_trace", {}).items():
                appendix_text += f"### {node.capitalize()} Agent Execution Trace\n"
                appendix_text += "```json\n" + json.dumps(trace_data, indent=2) + "\n```\n\n"
                
            report_sections["appendices"] = appendix_text

        # 8. Compute word counts
        word_counts = {}
        total_body = 0
        for k, text in report_sections.items():
            if k not in ["title", "appendices"]:
                w_count = self._count_words(text)
                word_counts[k] = w_count
                total_body += w_count
            else:
                word_counts[k] = self._count_words(text)

        # Compile final consolidated report string (backward compatibility)
        full_report_list = []
        if "title" in report_sections:
            full_report_list.append(f"# {report_sections['title']}\n")
        
        sections_order = [
            "abstract", "introduction", "literature_review", "research_questions", 
            "methodology", "results", "discussion", "limitations", 
            "future_research", "conclusion", "acknowledgements", "references", "appendices"
        ]
        
        for section in sections_order:
            if section in report_sections and section != "title":
                full_report_list.append(f"## {section.upper()}\n{report_sections[section]}\n")
                
        full_report = "\n".join(full_report_list)

        # Build trace summary
        agent_trace = state.get("agent_trace", {})
        agent_trace["writer"] = {
            "iterations": state.get("iteration_count", 0),
            "sections_generated": list(report_sections.keys()),
            "total_words": total_body,
            "section_word_counts": word_counts,
            "timestamp": datetime.now().isoformat()
        }

        logger.info(f"WriterAgent completed successfully! Total Academic body count: {total_body} words.")

        return {
            "report_sections": report_sections,
            "word_counts": word_counts,
            "total_word_count": total_body,
            "draft_report": full_report,
            "citation_map": {k: s["url"] for k, s in citation_map.items()}, # key -> url map for references
            "inline_citation_index": [{"key": k, "author": s["author"], "year": s.get("published_date") or "n.d.", "title": s["title"], "url": s["url"]} for k, s in citation_map.items()],
            "agent_trace": agent_trace,
            "execution_logs": [
                f"Writer completed section-by-section generation flow.",
                f"Successfully produced {len(report_sections)} sections.",
                f"Final compiled body word count: {total_body} words (Target: >= 6500)."
            ]
        }

writer_agent = WriterAgent()
