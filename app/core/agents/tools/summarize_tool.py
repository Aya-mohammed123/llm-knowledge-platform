# app/core/agents/tools/summarize_tool.py
from __future__ import annotations

from typing import Any, Dict, List

from app.services.retrieval_service import retrieve_chunks_for_rag
from app.core.llm.groq_client import GroqClient


class SummarizeTool:
    def __init__(self, llm: GroqClient) -> None:
        self.llm = llm

    async def __call__(self, args: Dict[str, Any]) -> Dict[str, Any]:
        stored_filename = args.get("stored_filename")
        question = str(args.get("question", "Summarize the document."))
        evidence = args.get("evidence") or []

        # If evidence not provided, retrieve it
        if not evidence:
            if not stored_filename:
                return {"summary": "Missing stored_filename to retrieve document chunks for summarization."}

            dim = int(args.get("dim", 1024))
            alpha = float(args.get("alpha", 0.6))
            top_k = int(args.get("top_k", 12))
            faiss_k = int(args.get("faiss_k", 30))
            bm25_k = int(args.get("bm25_k", 30))

            result = retrieve_chunks_for_rag(
                stored_filename=stored_filename,
                query="overall summary of the document",
                top_k=top_k,
                dim=dim,
                alpha=alpha,
                faiss_k=faiss_k,
                bm25_k=bm25_k,
            )
            evidence = result.get("chunks", []) or []

        if not evidence:
            return {"summary": "I couldn't retrieve any text from this document to summarize."}

        # Build summarization prompt
        chunks_text = "\n\n".join(
            f"[{c.get('chunk_id','chunk')}] {str(c.get('text','')).strip()}"
            for c in evidence[:12]
        )

        prompt = f"""
You are a helpful assistant. Summarize the following document evidence.

User request: {question}

Write:
1) 1-paragraph overview
2) Bullet list of main topics
3) Key takeaways (3-7 bullets)

Add citations like [chunk_id] after each bullet when relevant.

Evidence:
{chunks_text}
""".strip()

        summary = await self.llm.complete(prompt)
        return {"summary": summary}
