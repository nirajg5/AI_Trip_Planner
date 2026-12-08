"""FastAPI entry point for the AI trip planner and its browser frontend."""

from functools import lru_cache
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from agent.agentic_workflow import GraphBuilder


app = FastAPI(title="AI Travel Planner")

# The bundled frontend is same-origin. CORS also permits local development tools
# (such as a separate Live Server tab) to call the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    question: str


def _is_groq_generation_error(exc: Exception) -> bool:
    """Groq can reject a malformed generated tool call with HTTP 400."""
    body = getattr(exc, "body", None)
    if isinstance(body, dict):
        error = body.get("error", {})
        if isinstance(error, dict) and error.get("code") in {
            "output_parse_failed",
            "tool_use_failed",
        }:
            return True
    message = str(exc)
    return "output_parse_failed" in message or "tool_use_failed" in message


@lru_cache(maxsize=1)
def get_react_app():
    """Build the LangGraph agent once and reuse it across requests."""
    react_app = GraphBuilder(model_provider="groq")()

    # Graph rendering uses an online service, so keep it optional.
    if os.getenv("SAVE_GRAPH_PNG") == "1":
        try:
            graph_path = Path(__file__).with_name("my_graph.png")
            graph_path.write_bytes(react_app.get_graph().draw_mermaid_png())
            print(f"Graph saved as '{graph_path}'")
        except Exception as exc:
            print(f"Could not save graph image: {exc}")

    return react_app


@app.post("/query")
def query_travel_agent(query: QueryRequest):
    """Generate a travel plan for the frontend's /query request."""
    try:
        graph = get_react_app()
        for attempt in range(2):
            try:
                output = graph.invoke({"messages": [query.question]})
                break
            except Exception as exc:
                if attempt == 0 and _is_groq_generation_error(exc):
                    print("Groq returned an invalid generated tool call; retrying once.")
                    continue
                raise
        if isinstance(output, dict) and output.get("messages"):
            answer = output["messages"][-1].content
        else:
            answer = str(output)
        return {"answer": answer}
    except Exception as exc:
        return JSONResponse(status_code=500, content={"error": str(exc)})


# Mount last so it does not shadow /query or FastAPI's documentation routes.
FRONTEND_DIR = Path(__file__).resolve().parent / "frontend"
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
