- # A) Project overview
# LLM Knowledge Platform (RAG + Agents)

A production-ready **FastAPI** backend that ingests documents (PDF/TXT/MD), extracts & chunks text, builds **FAISS vector indexes + BM25 keyword indexes**, and serves **RAG chat** plus a **tool-using ReAct agent** through a clean API.

This repository contains all phases:
- Document ingestion & chunking
- Indexing (FAISS) + BM25
- Hybrid retrieval
- RAG answering with citations
- Agents + tools + ReAct step logs
- Production polish (rate limiting, sanitization, structured logging, metrics)
- Docker + healthchecks



##  Key Features
- **Ingestion pipeline**: upload → extract → chunk → index (vector + BM25)
- **Hybrid retrieval**: semantic search (FAISS) + lexical search (BM25)
- **RAG Chat API**: answers grounded in retrieved chunks + citations
- **Agent Chat API**: ReAct-style agent using tools (search, summarizer, calculator)
- **Production-ready middleware**: rate limiting, sanitization/security, structured logs
- **Observability**: `/health` + optional `/metrics`


##  High-Level Architecture

flowchart LR
  C[Client / UI] -->|HTTP| API[FastAPI API]
  API --> DOCS[Documents\nDATA_DIR/DOCS_DIR]
  API --> CHUNKS[Chunks JSON\n*.chunks.json]
  API --> FAISS[FAISS Vector Store\nVECTOR_DIR]
  API --> BM25[BM25 Store\nVECTOR_DIR]
  API --> LLM[Groq LLM API]


---

##  Tech Stack (Pinned Versions)

> Use your `requirements.txt` as the source of truth.

* **Python**: 3.12 (recommended)
* **FastAPI**: 0.111.0
* **Uvicorn**: 0.30.1
* **Pydantic**: 2.12.5
* **FAISS (CPU)**: 1.13.2
* **rank-bm25**: 0.2.2
* **sentence-transformers**: 5.2.0
* **transformers**: 4.57.6
* **torch**: 2.10.0
* **pypdf**: 6.6.0
* **Docker / Docker Compose**

---

- # B) Setup Instructions (Local Development)

## Prerequisites
* Python 3.12+
* pip
* (Recommended) virtual environment

## 1) Create & activate venv


python -m venv .venv
# Windows PowerShell
 .\env\Scripts\Activate.ps1   
# macOS/Linux
source .venv/bin/activate


## 2) Install dependencies


python -m pip install --upgrade pip
pip install -r requirements.txt

## 3) Environment variables

Create a `.env` file in the repo root. You can start from `.env.example`.

### `.env.example`
APP_NAME=llm-knowledge-platform
ENV=dev
LOG_LEVEL=INFO

HOST=0.0.0.0
PORT=8000

DATA_DIR=./data
DOCS_DIR=./data/documents
VECTOR_DIR=./data/vectorstores
LOG_DIR=./logs

# LLM (Groq)
GROQ_API_KEY=gsk_************************
GROQ_MODEL=llama-3.1-8b-instant
GROQ_TEMPERATURE=0.2
GROQ_MAX_TOKENS=700


### Environment Variables Table
| Variable         | Example                | Description                                            |
| ---------------- | ---------------------- | ------------------------------------------------------ |
| APP_NAME         | llm-knowledge-platform | App name used by FastAPI                               |
| ENV              | dev                    | Environment name                                       |
| LOG_LEVEL        | INFO                   | Logging level                                          |
| HOST             | 0.0.0.0                | Server host                                            |
| PORT             | 8000                   | Server port                                            |
| DATA_DIR         | ./data                 | Root data directory                                    |
| DOCS_DIR         | ./data/documents       | Where uploaded documents + extracted/chunks are stored |
| VECTOR_DIR       | ./data/vectorstores    | FAISS/BM25 storage per document                        |
| LOG_DIR          | ./logs                 | Log output directory                                   |
| GROQ_API_KEY     | gsk_***                | Groq API key                                           |
| GROQ_MODEL       | llama-3.1-8b-instant   | Groq model name                                        |
| GROQ_TEMPERATURE | 0.2                    | Generation temperature                                 |
| GROQ_MAX_TOKENS  | 700                    | Max generation tokens                                  |

## 4) Initialize directories

The app ensures directories exist at startup, but you can create them manually too:


mkdir -p data/documents data/vectorstores logs

## 5) Run locally

python -m uvicorn app.main:app --reload

Open:

* Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* Health: [http://127.0.0.1:8000/api/v1/health](http://127.0.0.1:8000/api/v1/health)

---

- # C)  Docker Deployment

## Build & Run


docker compose up --build


Open:

* [http://localhost:8000/docs](http://localhost:8000/docs)

## Persistence (Volumes)

Docker Compose maps:

* `./data:/app/data` → persists documents, extracted text, chunks, and indexes
* `./logs:/app/logs` → persists JSON logs

## Healthcheck

Docker healthcheck calls:

* `GET /api/v1/health`

Check status:


docker ps

## Troubleshooting

View container logs:


docker logs -f llm-knowledge-platform-api

---

#  Pipeline Verification 

If all these succeed, your pipeline is verified:

1. Upload
2. Extract
3. Chunk
4. Index (FAISS)
5. BM25 index
6. Search / Hybrid search / Retrieve
7. Chat
8. Agent chat

---

- # D) API Documentation

Base URL: `http://localhost:8000/api/v1`

## Endpoints

### Health

* `GET /health`

### Documents

* `POST /documents/upload`
* `POST /documents/{stored_filename}/extract`
* `POST /documents/{stored_filename}/chunk?chunk_size=800&overlap=150`
* `POST /documents/{stored_filename}/index?dim=1024`
* `POST /documents/{stored_filename}/bm25-index`

### Search & Retrieval

* `POST /search`
* `POST /hybrid-search`
* `POST /retrieve`

### Chat

* `POST /chat`

### Agents

* `POST /agents/chat`

### Metrics

* `GET /metrics`

> Note: `/metrics` requires `prometheus-client`.
> If not installed, it may return: `prometheus-client not installed`.

---

## cURL Examples

### 1) Health


curl http://localhost:8000/api/v1/health


### 2) Upload Document

curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "accept: application/json" \
  -F "file=@VR_Lec2.pdf"


### 3) Extract Text


curl -X POST "http://localhost:8000/api/v1/documents/VR_Lec2_YYYYMMDDHHMMSS.pdf/extract" \
  -H "accept: application/json"


### 4) Chunk Document


curl -X POST "http://localhost:8000/api/v1/documents/VR_Lec2_YYYYMMDDHHMMSS.pdf/chunk?chunk_size=800&overlap=150" \
  -H "accept: application/json"


### 5) Index (FAISS)


curl -X POST "http://localhost:8000/api/v1/documents/VR_Lec2_YYYYMMDDHHMMSS.pdf/index?dim=1024" \
  -H "accept: application/json"


### 6) BM25 Index

curl -X POST "http://localhost:8000/api/v1/documents/VR_Lec2_YYYYMMDDHHMMSS.pdf/bm25-index" \
  -H "accept: application/json"


### 7) Search

curl -X POST "http://localhost:8000/api/v1/search" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "stored_filename": "VR_Lec2_YYYYMMDDHHMMSS.pdf",
    "query": "what vr mean?",
    "top_k": 5,
    "dim": 1024
  }'


### 8) Hybrid Search

curl -X POST "http://localhost:8000/api/v1/hybrid-search" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "stored_filename": "VR_Lec2_YYYYMMDDHHMMSS.pdf",
    "query": "what vr mean?",
    "top_k": 5,
    "dim": 1024,
    "alpha": 0.6,
    "faiss_k": 20,
    "bm25_k": 20
  }'


### 9) Retrieve

curl -X POST "http://localhost:8000/api/v1/retrieve" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "stored_filename": "VR_Lec2_YYYYMMDDHHMMSS.pdf",
    "query": "what vr mean?",
    "top_k": 5,
    "dim": 1024,
    "alpha": 0.6,
    "faiss_k": 20,
    "bm25_k": 20
  }'


### 10) Chat (RAG)


curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "stored_filename": "VR_Lec2_YYYYMMDDHHMMSS.pdf",
    "query": "what is the meaning of VR?",
    "top_k": 5,
    "dim": 1024,
    "alpha": 0.6,
    "faiss_k": 20,
    "bm25_k": 20
  }'


### 11) Agent Chat


curl -X POST "http://localhost:8000/api/v1/agents/chat" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "stored_filename": "VR_Lec2_YYYYMMDDHHMMSS.pdf",
    "message": "can you summarize this pdf?",
    "max_steps": 6,
    "dim": 1024,
    "alpha": 0.6
  }'


---

## Request/Response Examples (Key Endpoints)

### Chat Request (example)

{
  "stored_filename": "VR_Lec2_20260131172639.pdf",
  "query": "what is the meaning of VR?",
  "top_k": 5,
  "dim": 1024,
  "alpha": 0.6,
  "faiss_k": 20,
  "bm25_k": 20
}


### Chat Response (example shape)

{
  "stored_filename": "VR_Lec2_20260131172639.pdf",
  "query": "what is the meaning of VR?",
  "answer": "....",
  "citations": [
    { "chunk_id": "VR_Lec2_20260131172639.pdf::chunk::1" }
  ]
}


### Agent Chat Request (example)


{
  "stored_filename": "VR_Lec2_20260131172639.pdf",
  "message": "can you summarize this pdf?",
  "max_steps": 6,
  "dim": 1024,
  "alpha": 0.6
}

### Error Response Example

{
  "detail": "Validation error"
}

---

- # E)Architecture & Design Decisions

## RAG Pipeline Flow

1. Upload document
2. Extract text (PDF/TXT/MD → plain text)
3. Chunk text with overlap + store `*.chunks.json`
4. Build FAISS index for semantic retrieval
5. Build BM25 index for keyword retrieval
6. Query → hybrid retrieval → top-k chunks
7. Prompt builder injects retrieved chunks into an instruction template
8. Groq LLM generates grounded answer + citations (chunk IDs)

## Agent Workflow (ReAct)

The agent follows a ReAct-style loop:

* decides an action: tool call (search/summarize/calculator) or final response
* logs steps for debugging and trust
* `max_steps` prevents infinite loops and controls cost

## Why Groq + llama-3.1-8b-instant

* Low latency
* Good quality for RAG-style Q&A
* Cost-effective for experimentation

---

- # f) LLM Integration

## Provider

* **Provider**: Groq
* **Model**: `llama-3.1-8b-instant`
* Config via `.env`:

  * `GROQ_TEMPERATURE`
  * `GROQ_MAX_TOKENS`

## Prompts

Prompts live under:

* `app/core/rag/prompting.py`
* `app/core/rag/prompt_builder.py`
* agent system prompt inside `app/core/agents/react_runner.py`

---

- #  g)Monitoring & Logging

## Logs

* Local logs directory: `./logs`
* In Docker container: `/app/logs`
* Logs are **structured JSON** (good for ELK / Loki later)

View logs:

docker logs -f llm-knowledge-platform-api

## Metrics

* `GET /api/v1/metrics`

> Note: Requires `prometheus-client`. If not installed, endpoint returns a message like:
> `prometheus-client not installed`

---

- #  I)Challenges & Solutions

1. **Keeping Docker runtime clean**

* Solution: multi-stage build + install dependencies from wheels only

2. **Improving retrieval accuracy**

* Solution: hybrid retrieval (FAISS + BM25) instead of one method

3. **Preventing abuse / unsafe inputs**

* Solution: rate limiting + sanitization + security middleware

4. **Debugging production issues**

* Solution: structured JSON logs + request middleware + health/metrics
