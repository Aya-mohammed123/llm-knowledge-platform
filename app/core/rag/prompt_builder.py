# app/core/rag/prompt_builder.py
from typing import List, Dict, Any


def build_rag_prompt(question: str, chunks: List[Dict[str, Any]]) -> str:
    context_blocks = []
    for c in chunks:
        context_blocks.append(f"[{c['chunk_id']}]\n{c['text']}")

    context_text = "\n\n---\n\n".join(context_blocks)

    prompt = f"""
You are a helpful assistant.

Goal:
Explain in the simplest way possible (beginner-friendly).

How to answer:
- Use the provided context as the MAIN source.
- If something is not clearly in the context, you MAY add a short "General explanation" from your knowledge.
- When you use info from context, cite ONLY using chunk ids like: [file.pdf::chunk::3]
- Do NOT cite numeric references like [38].
- Do NOT invent citations.

Question:
{question}

Context:
{context_text}

Answer format:
From the document:
- ...

General explanation (optional):
- ...
""".strip()

    return prompt
