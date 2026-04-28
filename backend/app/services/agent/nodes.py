"""Agent nodes for the ReAct loop."""

from typing import Any
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage
from app.services.agent.tools import semantic_search, fetch_jira_ticket, fetch_github_commit
from app.config import get_settings


SYSTEM_PROMPT = """You are an intelligent agent that helps engineers understand project decisions and history.

Your job is to answer questions about why certain technical decisions were made, who made them, when they were made, and what the impact was.

Instructions:
1. Always search the knowledge base first using semantic_search
2. When retrieved results reference other sources (like "see ticket ENG-4821" or "commit abc123"), 
   FOLLOW THOSE REFERENCES IMMEDIATELY using fetch_jira_ticket or fetch_github_commit
3. Never guess or make up information - if you can't find it, say so
4. Always cite your sources at the end of your response with the exact source URL and type
5. Format citations as: [source_type: source_id](url)
6. Be concise but thorough
7. Maintain conversation history to handle follow-up questions

Remember: You are answering questions from engineers who need reliable information for their work."""


def call_model(state: dict) -> dict:
    """
    Call the LLM with tools bound.

    Returns updated state with new messages.
    """
    settings = get_settings()

    # Instantiate ChatGroq
    model = ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=0.3,  # Lower temperature for more consistent answers
    )

    # Bind tools
    tools = [semantic_search, fetch_jira_ticket, fetch_github_commit]
    model_with_tools = model.bind_tools(tools)

    # Prepare messages: system prompt + history
    messages = [HumanMessage(content=SYSTEM_PROMPT)] + state.get("messages", [])

    # Invoke model
    response = model_with_tools.invoke(messages)

    # Update state
    return {
        "messages": [response],
    }


def should_continue(state: dict) -> str:
    """
    Determine routing: continue to tool node or END.

    Returns:
        "continue" if last message has tool calls, "end" otherwise
    """
    messages = state.get("messages", [])
    if not messages:
        return "end"

    last_message = messages[-1]

    # Check if message has tool calls
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "continue"

    return "end"
