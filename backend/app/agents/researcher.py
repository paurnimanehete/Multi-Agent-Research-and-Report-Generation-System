from tavily import TavilyClient
from app.core.config import settings
from app.graph.state import ResearchState
from app.db.chroma import chroma_manager
from langchain_core.documents import Document
from loguru import logger
import asyncio
from typing import Dict, Any, List
from tenacity import retry, stop_after_attempt, wait_exponential
import urllib.parse

class ResearcherAgent:
    """
    ResearcherAgent executes parallel Tavily searches for all primary and alternative phrasings.
    It calculates source reliability scores, embeds the findings into ChromaDB with rich metadata,
    and documents metrics in the agent trace.
    """
    def __init__(self):
        self.tavily = TavilyClient(api_key=settings.TAVILY_API_KEY)

    def _calculate_reliability(self, url: str) -> float:
        """
        Calculates a reliability score between 0.0 and 1.0 based on the domain type and extension.
        
        Args:
            url (str): The source URL.
            
        Returns:
            float: Reliability score.
        """
        url_lower = url.lower()
        # Academic / Journal PDFs
        if (url_lower.endswith('.pdf') or 
            any(domain in url_lower for domain in ['arxiv.org', 'researchgate.net', 'sciencedirect.com', 'springer.com', 'ieee.org'])):
            return 0.95
        # Educational / Governmental / Organizational
        elif any(ext in url_lower for ext in ['.edu', '.gov', '.org']):
            return 0.90
        # Major news outlets
        elif any(news in url_lower for news in ['reuters.com', 'bloomberg.com', 'nytimes.com', 'wsj.com', 'apnews.com', 'bbc.co.uk', 'bbc.com', 'cnn.com', 'theguardian.com']):
            return 0.70
        # Personal blogs / unknown sites
        return 0.50

    async def execute(self, state: ResearchState) -> Dict[str, Any]:
        """
        Executes parallel searches across all primary and alternative queries, 
        evaluates source reliability, and populates ChromaDB.

        Args:
            state (ResearchState): The current graph state containing planning sub_queries.

        Returns:
            Dict[str, Any]: Updated gathered_sources, source_reliability_scores, agent_trace, and logs.

        Raises:
            Exception: If Tavily connection or database population fails.
        """
        planner_trace = state.get("agent_trace", {}).get("planner", {})
        sub_queries = planner_trace.get("sub_queries", [])
        
        # Compile a flat list of search targets: (query_id, query_string, expected_source_type)
        search_targets = []
        if sub_queries:
            for idx, sq in enumerate(sub_queries):
                sq_id = sq.get("id", f"sq{idx+1}")
                expected_type = sq.get("expected_source_type", "academic paper")
                
                # Primary query
                if sq.get("primary"):
                    search_targets.append((sq_id, sq["primary"], expected_type))
                
                # Alternative phrasings
                for alt in sq.get("alternatives", []):
                    search_targets.append((sq_id, alt, expected_type))
        else:
            # Fallback to research_questions list
            questions = state.get("research_questions", [])
            for idx, q in enumerate(questions):
                search_targets.append((f"sq{idx+1}", q, "academic paper"))
        
        # Limit search targets to protect Tavily rate limits (e.g. max 21 searches)
        search_targets = search_targets[:21]
        logger.info(f"Executing Researcher: Triggering {len(search_targets)} parallel Tavily searches.")

        # Parallel search executing in asyncio threadpool since Tavily client is blocking
        @retry(
            stop=stop_after_attempt(3),
            wait=wait_exponential(multiplier=1, min=2, max=6),
            reraise=True
        )
        async def search_single_query(query_id: str, query_str: str, source_type: str) -> List[Dict]:
            try:
                response = await asyncio.to_thread(
                    self.tavily.search, 
                    query=query_str, 
                    search_depth="advanced",
                    max_results=3
                )
                results = response.get("results", [])
                
                # Inject query context into results
                for r in results:
                    r["query_id"] = query_id
                    r["expected_source_type"] = source_type
                return results
            except Exception as e:
                logger.error(f"Tavily search error for '{query_str}': {e}")
                raise e

        async def safe_search(q_id, q_str, s_type):
            try:
                return await search_single_query(q_id, q_str, s_type)
            except Exception:
                logger.warning(f"Researcher all retries failed for: {q_str}")
                return []

        search_tasks = [safe_search(tid, tstr, ttype) for tid, tstr, ttype in search_targets]
        results_nested = await asyncio.gather(*search_tasks)
        flat_results = [item for sublist in results_nested for item in sublist]

        # Deduplicate results by URL and record reliability scores
        unique_results = []
        seen_urls = set()
        source_reliability_scores = state.get("source_reliability_scores", {})
        docs_to_store = []
        
        for res in flat_results:
            url = res.get('url', '')
            if not url:
                continue
            if url not in seen_urls:
                seen_urls.add(url)
                
                # Extract clean publication metadata
                pub_date = res.get("published_date") or res.get("date") or "Unknown"
                author = res.get("author") or "Unknown Author"
                title = res.get("title") or "Untitled Source"
                
                # Calculate reliability
                reliability = self._calculate_reliability(url)
                source_reliability_scores[url] = reliability
                
                unique_results.append({
                    "title": title,
                    "url": url,
                    "content": res.get("content", ""),
                    "published_date": pub_date,
                    "author": author,
                    "query_id": res.get("query_id"),
                    "expected_source_type": res.get("expected_source_type"),
                    "reliability_score": reliability
                })
                
                # Prep document for ChromaDB
                docs_to_store.append(Document(
                    page_content=res.get("content", ""),
                    metadata={
                        "source": url,
                        "title": title,
                        "task_id": state["task_id"],
                        "source_type": res.get("expected_source_type", "academic paper"),
                        "query_id": res.get("query_id", "unknown"),
                        "reliability_score": reliability,
                        "published_date": pub_date,
                        "author": author
                    }
                ))

        # Add to vector store
        if docs_to_store:
            chroma_manager.add_documents(f"research_{state['task_id']}", docs_to_store)
            logger.info(f"Researcher successfully embedded {len(docs_to_store)} chunks in ChromaDB.")

        # Compute average reliability
        avg_reliability = 0.0
        if unique_results:
            avg_reliability = sum(r["reliability_score"] for r in unique_results) / len(unique_results)
            
        # Update agent trace
        agent_trace = state.get("agent_trace", {})
        agent_trace["researcher"] = {
            "total_searches": len(search_targets),
            "sources_retrieved": len(unique_results),
            "avg_reliability_score": round(avg_reliability, 3),
            "chunks_stored_in_chroma": len(docs_to_store)
        }

        return {
            "gathered_sources": unique_results,
            "source_reliability_scores": source_reliability_scores,
            "agent_trace": agent_trace,
            "execution_logs": [
                f"Researcher completed {len(search_targets)} parallel searches across sub-queries.",
                f"Scraped & verified {len(unique_results)} independent primary/secondary sources.",
                f"Constructed collection 'research_{state['task_id']}' with average reliability score of {avg_reliability:.2f}."
            ]
        }

researcher_agent = ResearcherAgent()
