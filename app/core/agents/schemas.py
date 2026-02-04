# app/core/agents/schemas.py
from __future__ import annotations

from pydantic import BaseModel, Field
from typing import Any, Dict, List, Literal, Optional


class EvidenceChunk(BaseModel):
    chunk_id: str
    chunk_index: int
    start_char: int
    end_char: int
    score: float
    text: str


class AgentActionTool(BaseModel):
    name: Literal["search", "summarize", "calculator"]
    arguments: Dict[str, Any] = Field(default_factory=dict)


class AgentAction(BaseModel):
    type: Literal["tool", "final", "ask_user"]
    thought: str
    tool: Optional[AgentActionTool] = None
    final: Optional[str] = None
    question: Optional[str] = None


class AgentStepLog(BaseModel):
    step: int
    action_type: str
    thought: str
    tool_name: Optional[str] = None
    tool_args: Optional[Dict[str, Any]] = None
    tool_result_preview: Optional[str] = None


class AgentRunResult(BaseModel):
    final_answer: str
    evidence: List[EvidenceChunk] = Field(default_factory=list)
    step_logs: List[AgentStepLog] = Field(default_factory=list)
