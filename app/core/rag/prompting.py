# app/core/rag/prompting.py
from __future__ import annotations
from typing import List, Dict, Any


def build_rag_messages(query: str, chunks: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    """
    More flexible prompt:
    - Use context as primary source
    - If missing, allow general explanation
    - Cite chunk_id only when using context
    - Explain in the simplest way
    """
    context_blocks = []
    for c in chunks:
        context_blocks.append(f"[{c['chunk_id']}]\n{c['text']}")

    context = "\n\n---\n\n".join(context_blocks)

    system = (
    "You are a helpful assistant.\n"
    "Explain in a VERY simple and clear way (like teaching a beginner).\n"
    "Use the provided context as your MAIN source.\n"
    "If the context does not contain enough information to answer, say exactly: "
    "\"I don't know based on the provided document.\" Then you MAY add a short "
    "'General explanation' from your own knowledge (no citations).\n"
    "When you use information from the context, cite ONLY using the chunk id format like: [stored.pdf::chunk::12].\n"
    "Do NOT invent chunk ids.\n"
    "Keep the answer short, structured, and easy.\n"
    "General explanation must be short (max 4 sentences).\n"
    "Do not give medical diagnosis or treatment instructions.\n"
    "If the question is medical, add one short line: 'If you are concerned, ask a clinician.'\n"
)


    user = (
        f"Question:\n{query}\n\n"
        f"Context:\n{context}\n\n"
        "Write an easy answer.\n"
        "- First:(with citations when used)\n"
        "- Then (optional): 'General explanation:' (no citations)\n"
    )

    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
