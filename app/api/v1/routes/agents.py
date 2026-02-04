from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Any, Dict

from app.core.agents.tool_registry import ToolRegistry
from app.core.agents.react_runner import ReActRunner
from app.core.agents.tools.search_tool import SearchTool
from app.core.agents.tools.summarize_tool import SummarizeTool
from app.core.agents.tools.calculator_tool import CalculatorTool

# ✅ use the shared singleton client (created once)
from app.core.llm.deps import groq_client

# ✅ caching utilities
from app.core.security.cache import TTLCache, CacheConfig, make_cache_key

# ✅ sanitization
from app.core.security.sanitize import sanitize_user_message


router = APIRouter(prefix="/agents", tags=["agents"])

CACHE_TTL = 60
agent_cache = TTLCache(CacheConfig(ttl_seconds=CACHE_TTL, max_items=300))


class AgentChatRequest(BaseModel):
    stored_filename: str = Field(min_length=1, max_length=200)
    message: str = Field(min_length=1, max_length=2000)
    max_steps: int = Field(default=6, ge=1, le=12)
    dim: int = Field(default=1024, ge=128, le=4096)
    alpha: float = Field(default=0.6, ge=0.0, le=1.0)


@router.post("/chat")
async def agent_chat(req: AgentChatRequest) -> Dict[str, Any]:
    # ✅ 1) sanitize FIRST (before cache key + before runner)
    s = sanitize_user_message(req.message, max_len=2000)
    if s.blocked:
        raise HTTPException(status_code=400, detail=f"Blocked input: {s.reason}")
    clean_msg = s.cleaned

    # ✅ 2) cache key must use the sanitized message
    payload_for_cache = {
        "stored_filename": req.stored_filename,
        "message": clean_msg,
        "max_steps": req.max_steps,
        "dim": req.dim,
        "alpha": req.alpha,
    }
    cache_key = make_cache_key("agents_chat", payload_for_cache)

    cached = agent_cache.get(cache_key)
    if cached is not None:
        # ✅ do NOT mutate cached object; return a shallow copy
        return {
            **cached,
            "cache": {"hit": True, "ttl_seconds": CACHE_TTL},
        }

    # ✅ 3) normal processing (cache miss)
    llm = groq_client

    tools = ToolRegistry()
    tools.register("search", SearchTool())
    tools.register("summarize", SummarizeTool(llm))
    tools.register("calculator", CalculatorTool())

    runner = ReActRunner(llm, tools)

    result = await runner.run(
        stored_filename=req.stored_filename,
        user_message=clean_msg,  #  use sanitized message
        max_steps=req.max_steps,
        dim=req.dim,
        alpha=req.alpha,
    )

    response: Dict[str, Any] = {
        "stored_filename": req.stored_filename,
        "message": clean_msg,  # return sanitized message
        "final_answer": result.final_answer,
        "evidence": [e.model_dump() for e in result.evidence],
        "step_logs": [s.model_dump() for s in result.step_logs],
        "cache": {"hit": False, "ttl_seconds": CACHE_TTL},
    }

    agent_cache.set(cache_key, response)
    return response
