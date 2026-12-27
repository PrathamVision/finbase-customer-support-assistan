# FinBase AI Customer Support Assistant

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![ChromaDB](https://img.shields.io/badge/ChromaDB-vector%20store-orange)
![Gemini](https://img.shields.io/badge/LLM-Gemini-4285F4?logo=google&logoColor=white)

A retrieval-augmented (RAG) support assistant for a FinTech company. It answers questions from six FinBase policy PDFs, shows the document, page and section behind each answer, handles follow-up questions and declines questions the documents don't cover.

**Live demo:** not deployed yet

## Features

- Answers grounded in the policy documents, with expandable source citations
- Hybrid search: vector similarity plus BM25 keyword search
- Follow-up questions within a conversation
- Safe fallback for unsupported questions
- Checks that figures in an answer appear in the retrieved text
- Topic shortcuts, loading and error states

## Screenshots

### Cited answers
![Chat answers with sources](docs/images/chat-answers.png)

### FD rates for regular and senior customers
![Fixed deposit rates answer](docs/images/fd-rates.png)

### Multiple sources
![Savings account answer with three sources](docs/images/savings-sources.png)

### Retrieval check and API logs
The expected figures appeared in the search results for 18 of 18 questions that have them. This checks retrieval only, not the generated answers.

![Retrieval check output and backend logs](docs/images/retrieval-check.png)

### Frontend dev server
![Vite dev server running](docs/images/frontend-running.png)

## Architecture

```mermaid
flowchart LR
  P[6 PDFs] --> X[Extract text and tables] --> K[Clean and chunk] --> V[(ChromaDB)]
  Q[React UI] --> A[FastAPI] --> R[Rewrite follow-up] --> H[Vector + BM25 search]
  V --> H --> L[Gemini] --> G[Citation and figure checks] --> Q
```

## Tech stack

| Layer | Technology |
| --- | --- |
| Frontend | React, Vite |
| Backend | FastAPI, Pydantic |
| PDF extraction | PyMuPDF |
| Embeddings | all-MiniLM-L6-v2 (FastEmbed) |
| Vector store | ChromaDB |
| Keyword search | rank-bm25 |
| LLM | Google Gemini |

## Project structure

```text
backend/
  app/
    routes/       API endpoints
    schemas/      request and response models
    services/     loading, chunking, retrieval, LLM
    evaluation/   test questions and metrics
  data/           six knowledge-base PDFs
  check.py        retrieval check without LLM calls
frontend/src/     React chat interface
tests/            unit tests
Dockerfile        single-service build
```

## Getting started (Windows PowerShell)

Requirements: Python 3.12, Node.js 22 and a Gemini API key.

**Backend**

```powershell
cd backend
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env    # then add your API key
.\venv\Scripts\python.exe -m app.services.vector_store
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

**Frontend** (second terminal)

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. API documentation is at http://127.0.0.1:8000/docs.

## Environment variables

| Name | Purpose |
| --- | --- |
| `LLM_API_KEY` | Gemini API key (required) |
| `LLM_MODEL` | Gemini model name |
| `VECTOR_DB_PATH` | ChromaDB folder |
| `FRONTEND_URL` | Allowed frontend origin (CORS) |
| `TOP_K` | Number of chunks retrieved (default 10) |
| `VITE_API_URL` | Backend URL, for a separately hosted frontend |

Never commit `.env`.

## API

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | `/api/chat` | Body: `question`, `conversation_id`. Returns `answer`, `sources`, `grounded` |
| DELETE | `/api/chat/{conversation_id}` | Clears conversation memory |
| GET | `/api/health` | Health check |

## Design choices

- Section-aware chunks of 700 characters with 100 overlap, tagged with page, section and policy code.
- Table rows are rewritten as `Header: value` so figures stay with their columns.
- Repeated FAQ entries are de-duplicated and limited so policy sections are not crowded out.
- Sources are built from stored metadata, not from the model's text.

## Testing and evaluation

```powershell
# from the project root
.\backend\venv\Scripts\python.exe -m pytest tests

# from backend
.\venv\Scripts\python.exe check.py
.\venv\Scripts\python.exe -m app.evaluation.evaluate
```

The evaluation reports hit rate, precision, MRR, value recall, citation accuracy and abstention accuracy, and saves details to `app/evaluation/results.json`.

## Limitations and future work

- Conversation memory is lost when the server restarts.
- Scanned PDFs would need OCR.
- The figure check cannot detect a correct number attached to the wrong product.
- Possible additions: reranker, streaming responses, persistent chat history.

## Author

**Prathmesh Gaikwad** · [GitHub](https://github.com/PrathamVision) · [LinkedIn](https://www.linkedin.com/in/prathmesh-gaikwad-8b2a89298/) · [Portfolio](https://prathmesh-portfolio-jet.vercel.app/)
