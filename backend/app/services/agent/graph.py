"""LangGraph state graph assembly."""

from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from app.services.agent.state import AgentState
from app.services.agent.nodes import call_model, should_continue
from app.services.agent.tools import semantic_search, fetch_jira_ticket, fetch_github_commit


def create_agent_graph():
    """Create and compile the agent graph."""
    graph_builder = StateGraph(AgentState)

    # Register nodes
    graph_builder.add_node("agent", call_model)

    # ToolNode automatically executes tools and returns results
    tools = [semantic_search, fetch_jira_ticket, fetch_github_commit]
    tool_node = ToolNode(tools)
    graph_builder.add_node("tools", tool_node)

    # Set entry point
    graph_builder.add_edge(START, "agent")

    # Conditional edge from agent
    graph_builder.add_conditional_edges(
        "agent",
        should_continue,
        {
            "continue": "tools",
            "end": END,
        },
    )

    # Edge from tools back to agent (ReAct loop)
    graph_builder.add_edge("tools", "agent")

    # Compile the graph
    return graph_builder.compile()


# Create agent graph at module load time
agent_graph = create_agent_graph()
