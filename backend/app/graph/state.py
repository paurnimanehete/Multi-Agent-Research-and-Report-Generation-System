from typing import List, TypedDict, Annotated, Union, Dict, Any
import operator

class ResearchState(TypedDict):
    # Core inputs/outputs
    user_query: str
    research_questions: List[str]
    gathered_sources: Annotated[List[dict], operator.add]
    verified_claims: List[dict]
    contested_claims: List[dict]
    unverified_claims: List[dict]
    draft_report: str
    final_report: str
    report_sections: Dict[str, str]
    
    # Metadata and tracking
    citations: List[str]
    confidence_scores: dict
    critic_feedback: str
    iteration_count: int
    execution_logs: Annotated[List[str], operator.add]
    task_status: str
    task_id: str

    # Advanced Academic Fields
    word_counts: Dict[str, int]
    total_word_count: int
    citation_map: Dict[str, str]
    inline_citation_index: List[dict]
    tables: List[dict]
    thematic_areas: List[str]
    source_reliability_scores: Dict[str, float]
    agent_trace: Dict[str, Any]
    report_type: str                          # "academic" | "literature_review" | "technical" | "conference"
    target_word_count: int                    # user-set, default 7500
    citation_style: str                       # "apa7" | "ieee" | "mla"
    critic_scores_history: List[dict]         # score per iteration
    section_generation_order: List[str]

