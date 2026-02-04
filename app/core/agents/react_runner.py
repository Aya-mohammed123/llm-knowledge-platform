# app/core/agents/react_runner.py
from __future__ import annotations

import json
import re
from typing import Any, Dict, List

from app.core.agents.schemas import AgentAction, AgentRunResult, AgentStepLog, EvidenceChunk
from app.core.agents.tool_registry import ToolRegistry
from app.core.llm.groq_client import GroqClient


REACT_SYSTEM = """
You are a research agent that can use tools.

You MUST respond with a SINGLE valid JSON object.
No markdown. No extra text.

Allowed actions:
1) {"type":"tool","thought":"...","tool":{"name":"search|summarize|calculator","arguments":{...}}}
2) {"type":"final","thought":"...","final":"..."}

Rules:
- If the user message is a pure math expression, use tool=calculator then return final.
- Prefer tool=search if the answer needs citations from the document.
- search arguments MUST include: stored_filename, query
- summarize arguments MUST include: question, evidence (list of chunks)

Citations:
- If you used search and are answering from the document, include citations like [chunk_id].
""".strip()


_MATH_EXPR_RE = re.compile(r"^\s*[\d\.\+\-\*\/\(\)\s]+\s*$")

# Simple intent detection for summarization
_SUMMARY_INTENT_RE = re.compile(
    r"\b(summarize|summary|تلخيص|لخص|سَمِّر|sammarize|sammari[sz]e)\b", re.IGNORECASE
)


def safe_preview(obj: Any, limit: int = 600) -> str:
    try:
        return json.dumps(obj, ensure_ascii=False, default=str)[:limit]
    except Exception as e:
        return f"(preview_failed: {type(e).__name__}: {e})"


class ReActRunner:
    def __init__(self, llm: GroqClient, tools: ToolRegistry) -> None:
        self.llm = llm
        self.tools = tools

    async def run(
        self,
        stored_filename: str,
        user_message: str,
        max_steps: int = 6,
        dim: int = 1024,
        alpha: float = 0.6,
    ) -> AgentRunResult:
        step_logs: List[AgentStepLog] = []
        evidence: List[EvidenceChunk] = []

        msg = (user_message or "").strip()

        # 1) Fast path: calculator
        if _MATH_EXPR_RE.match(msg):
            tool_fn = self.tools.get("calculator")
            tool_args = {"expression": msg}
            tool_result = await tool_fn(tool_args)

            step_logs.append(
                AgentStepLog(
                    step=1,
                    action_type="tool",
                    thought="User message looks like a math expression. Using calculator.",
                    tool_name="calculator",
                    tool_args=tool_args,
                    tool_result_preview=safe_preview(tool_result),
                )
            )

            if "result" in tool_result:
                return AgentRunResult(final_answer=str(tool_result["result"]), evidence=[], step_logs=step_logs)

            return AgentRunResult(
                final_answer=f"Calculator error: {tool_result.get('error', 'unknown')}",
                evidence=[],
                step_logs=step_logs,
            )

        # 2) Deterministic summarize route: Search -> Summarize
        if _SUMMARY_INTENT_RE.search(msg):
            # Step A: retrieve enough coverage for summarization
            search_fn = self.tools.get("search")
            search_args = {
                "stored_filename": stored_filename,
                # Better global query than "summarize pdf"
                "query": "overview of the document main topics key points",
                "dim": dim,
                "alpha": alpha,
                "top_k": 12,
                "faiss_k": 40,
                "bm25_k": 40,
            }
            search_res = await search_fn(search_args)
            step_logs.append(
                AgentStepLog(
                    step=1,
                    action_type="tool",
                    thought="User asked for a summary. Retrieving representative chunks first.",
                    tool_name="search",
                    tool_args=search_args,
                    tool_result_preview=safe_preview(search_res),
                )
            )

            chunks = search_res.get("chunks", []) or []
            evidence = [EvidenceChunk(**c) for c in chunks] if chunks else []

            if not evidence:
                return AgentRunResult(
                    final_answer="I couldn't retrieve text chunks for this document. Make sure you ran extract/chunk/index for this PDF.",
                    evidence=[],
                    step_logs=step_logs,
                )

            # Step B: summarize using the retrieved evidence
            summarize_fn = self.tools.get("summarize")
            summarize_args = {
                "stored_filename": stored_filename,
                "question": msg,
                "evidence": [e.model_dump() for e in evidence],
            }
            sum_res = await summarize_fn(summarize_args)

            step_logs.append(
                AgentStepLog(
                    step=2,
                    action_type="tool",
                    thought="Summarizing retrieved chunks.",
                    tool_name="summarize",
                    tool_args=summarize_args,
                    tool_result_preview=safe_preview(sum_res),
                )
            )

            return AgentRunResult(
                final_answer=str(sum_res.get("summary", "")) or "I couldn't generate a summary.",
                evidence=evidence,
                step_logs=step_logs,
            )

        # 3) Normal agent loop (best-effort; no ask_user)
        scratch: List[str] = []
        seen_calls: Dict[str, int] = {}

        for step in range(1, max_steps + 1):
            evidence_brief = "\n".join(
                f"- [{c.chunk_id}] {c.text[:220].replace('\\n', ' ')}..."
                for c in evidence[:6]
            ) or "(no evidence yet)"

            prompt = f"""
{REACT_SYSTEM}

Context:
stored_filename={stored_filename}
user_message={msg}
dim={dim}
alpha={alpha}

Current evidence:
{evidence_brief}

Scratch:
{chr(10).join(scratch[-6:])}

Now choose your next action JSON.
""".strip()

            raw = await self.llm.complete(prompt)

            try:
                action = AgentAction.model_validate_json(raw)
            except Exception:
                action = AgentAction(
                    type="tool",
                    thought="Invalid JSON from model. I will search first.",
                    tool={"name": "search", "arguments": {"stored_filename": stored_filename, "query": msg}},
                )

            # Remove ask_user behavior: convert to best-effort search
            if action.type == "ask_user":
                action = AgentAction(
                    type="tool",
                    thought="User request is broad. I will search the document and answer best-effort.",
                    tool={
                        "name": "search",
                        "arguments": {
                            "stored_filename": stored_filename,
                            "query": msg,
                            "dim": dim,
                            "alpha": alpha,
                            "top_k": 8,
                        },
                    },
                )

            if action.type == "final":
                step_logs.append(AgentStepLog(step=step, action_type="final", thought=action.thought))
                return AgentRunResult(final_answer=action.final or "", evidence=evidence, step_logs=step_logs)

            tool_name = action.tool.name if action.tool else "search"
            tool_args = action.tool.arguments if action.tool else {}

            if tool_name == "search":
                tool_args.setdefault("stored_filename", stored_filename)
                tool_args.setdefault("query", msg)
                tool_args.setdefault("dim", dim)
                tool_args.setdefault("alpha", alpha)

            # Ensure summarize always has evidence
            if tool_name == "summarize" and not tool_args.get("evidence"):
                tool_name = "search"
                tool_args = {
                    "stored_filename": stored_filename,
                    "query": msg,
                    "dim": dim,
                    "alpha": alpha,
                    "top_k": 10,
                }

            call_key = f"{tool_name}:{json.dumps(tool_args, sort_keys=True, ensure_ascii=False, default=str)}"
            seen_calls[call_key] = seen_calls.get(call_key, 0) + 1

            if seen_calls[call_key] >= 3:
                # Force final using current evidence
                if evidence:
                    forced = "\n".join([f"- {c.text.strip()} [{c.chunk_id}]" for c in evidence[:4]])
                    step_logs.append(
                        AgentStepLog(
                            step=step,
                            action_type="final",
                            thought=f"Repeated same tool call {seen_calls[call_key]} times; forcing final using existing evidence.",
                        )
                    )
                    return AgentRunResult(
                        final_answer=f"Best-effort answer from retrieved evidence:\n{forced}",
                        evidence=evidence,
                        step_logs=step_logs,
                    )

                step_logs.append(
                    AgentStepLog(
                        step=step,
                        action_type="final",
                        thought=f"Repeated same tool call {seen_calls[call_key]} times; stopping to avoid loop.",
                    )
                )
                return AgentRunResult(
                    final_answer="I kept repeating retrieval without getting evidence. Ensure the document is indexed, then retry.",
                    evidence=evidence,
                    step_logs=step_logs,
                )

            tool_fn = self.tools.get(tool_name)
            tool_result = await tool_fn(tool_args)

            step_logs.append(
                AgentStepLog(
                    step=step,
                    action_type="tool",
                    thought=action.thought,
                    tool_name=tool_name,
                    tool_args=tool_args,
                    tool_result_preview=safe_preview(tool_result),
                )
            )

            scratch.append(f"Tool={tool_name} done.")

            if tool_name == "search":
                chunks = tool_result.get("chunks", []) or []
                evidence = [EvidenceChunk(**c) for c in chunks] if chunks else []

                if not evidence:
                    return AgentRunResult(
                        final_answer="I couldn't find evidence in the document. Make sure you indexed it and try a different keyword.",
                        evidence=[],
                        step_logs=step_logs,
                    )

        return AgentRunResult(
            final_answer="I reached the maximum steps. Try re-asking with more specific keywords.",
            evidence=evidence,
            step_logs=step_logs,
        )
