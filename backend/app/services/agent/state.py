"""Agent state definition using TypedDict."""

from typing import TypedDict, Annotated, List
from langgraph.graph import add_messages
from langchain_core.messages import BaseMessage


class AgentState(TypedDict):
    """Complete state for the agent throughout its execution."""

    query: str  # Original user query
    messages: Annotated[List[BaseMessage], add_messages]  # Message history with auto-merge
    retrieved_chunks: List[dict]  # Search results from vector store
    tool_calls_made: List[str]  # Tool names already called to prevent loops
    final_answer: str  # Final response to user
    citations: List[dict]  # List of source citations
