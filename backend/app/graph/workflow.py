from langgraph.graph import StateGraph, END
from app.graph.state import ResearchState
from app.agents.planner import planner_agent
from app.agents.researcher import researcher_agent
from app.agents.fact_checker import fact_checker_agent
from app.agents.writer import writer_agent
from app.agents.critic import critic_agent
from loguru import logger

def create_research_graph():
    workflow = StateGraph(ResearchState)

    # Add Nodes
    workflow.add_node("planner", planner_agent.execute)
    workflow.add_node("researcher", researcher_agent.execute)
    workflow.add_node("fact_checker", fact_checker_agent.execute)
    workflow.add_node("writer", writer_agent.execute)
    workflow.add_node("critic", critic_agent.execute)

    # Set Entry Point
    workflow.set_entry_point("planner")

    # Define Edges
    workflow.add_edge("planner", "researcher")
    workflow.add_edge("researcher", "fact_checker")
    workflow.add_edge("fact_checker", "writer")
    workflow.add_edge("writer", "critic")

    # Conditional Edge from Critic
    def should_continue(state: ResearchState):
        if state["task_status"] == "completed":
            return END
        return "writer"

    workflow.add_conditional_edges(
        "critic",
        should_continue,
        {
            END: END,
            "writer": "writer"
        }
    )

    return workflow.compile()

research_graph = create_research_graph()
