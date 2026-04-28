"""Query router for agent-driven search and retrieval."""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage
import json
import asyncio

from app.models.query import QueryRequest, QueryResponse, Citation
from app.services.agent.graph import agent_graph
from app.services.agent.state import AgentState

router = APIRouter()


@router.post("/")
async def query(request: QueryRequest) -> QueryResponse:
    """
    Query the agent with a question.

    The agent performs multi-hop retrieval, following cross-references
    and live-fetching external sources (Jira, GitHub) as needed.

    Args:
        request: QueryRequest with question

    Returns:
        QueryResponse with answer and citations
    """
    try:
        # Initialize agent state
        state: AgentState = {
            "query": request.question,
            "messages": [HumanMessage(content=request.question)],
            "retrieved_chunks": [],
            "tool_calls_made": [],
            "final_answer": "",
            "citations": [],
        }

        # Run agent synchronously (invoke, not ainvoke, to avoid async issues)
        result = agent_graph.invoke(state)

        # Extract final answer from messages
        final_answer = ""
        citations = []

        if result.get("messages"):
            # The last message should be from the model
            last_message = result["messages"][-1]
            if hasattr(last_message, "content"):
                final_answer = last_message.content

        # Parse citations from answer (simple regex for [source_type: id](url))
        import re

        citation_pattern = r"\[([^:]+):\s*([^\]]+)\]\(([^)]+)\)"
        for match in re.finditer(citation_pattern, final_answer):
            source_type, source_id, source_url = match.groups()
            citations.append(
                Citation(
                    source_type=source_type,
                    source_id=source_id,
                    source_url=source_url,
                )
            )

        return QueryResponse(answer=final_answer, citations=citations)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Query failed: {str(e)}",
        )


@router.get("/stream")
async def query_stream(question: str):
    """
    Stream agent response tokens as they are generated.

    Streams server-sent events with tokens for real-time typewriter effect.

    Args:
        question: Query string

    Returns:
        StreamingResponse with event stream
    """
    async def event_generator():
        try:
            # Initialize agent state
            state: AgentState = {
                "query": question,
                "messages": [HumanMessage(content=question)],
                "retrieved_chunks": [],
                "tool_calls_made": [],
                "final_answer": "",
                "citations": [],
            }

            # Stream from agent graph
            async for event in agent_graph.astream(state, stream_mode="messages"):
                # Each event is (message_type, message)
                if isinstance(event, tuple) and len(event) == 2:
                    msg_type, message = event
                    if hasattr(message, "content") and message.content:
                        # Yield content as SSE
                        yield f'data: {json.dumps({"token": message.content})}\n\n'

            # End stream
            yield 'data: [DONE]\n\n'

        except Exception as e:
            yield f'data: {json.dumps({"error": str(e)})}\n\n'

    return StreamingResponse(event_generator(), media_type="text/event-stream")
