from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional
from agents.planner import planner_node
from agents.researcher import researcher_node
from agents.analyst import analyst_node
from agents.critic import critic_node


class VertexState(TypedDict):
    ticker: str
    subtasks: Optional[list]
    raw_data: Optional[dict]
    analyst_brief: Optional[dict]
    critique: Optional[dict]
    step: Optional[str]


def build_graph():
    graph = StateGraph(VertexState)

    graph.add_node("planner", planner_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("analyst", analyst_node)
    graph.add_node("critic", critic_node)

    graph.set_entry_point("planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "analyst")
    graph.add_edge("analyst", "critic")
    graph.add_edge("critic", END)

    return graph.compile()


def run_vertex(ticker: str) -> dict:
    graph = build_graph()
    initial_state = VertexState(
        ticker=ticker.upper(),
        subtasks=None,
        raw_data=None,
        analyst_brief=None,
        critique=None,
        step="start",
    )
    result = graph.invoke(initial_state)
    return result
