# FinBase AI Customer Support Assistant

A RAG assistant that answers questions from six FinBase policy PDFs, cites document, page and section, handles follow-ups and declines unsupported questions.

## Architecture
```mermaid
flowchart LR
  P[6 PDFs] --> X[PyMuPDF text + tables] --> C[Clean] --> K[Section-aware chunks] --> E[MiniLM embeddings] --> V[(ChromaDB)]
  Q[React question] --> A[FastAPI] --> R[Rewrite follow-up] --> H[Vector + BM25]
  V --> H --> L[Gemini, grounded prompt] --> G[Citation and number checks] --> Q
```

## Design choices
- **Data:** tables become `Header: value` rows; repeated headers/footers are removed. PDFs must be in `backend/data/`.
- **Chunking:** 700 characters, 100 overlap, split by section, with page, category and policy codes as metadata.
- **Embeddings:** all-MiniLM-L6-v2 through FastEmbed (ONNX, much lighter than PyTorch).
- **Retrieval:** top 10, keyword and vector results interleaved, cosine similarity threshold 0.30.
- **Safeguards:** threshold, grounded prompt, `NOT_FOUND` abstention, citations required and built from metadata, numbers must appear in the context.

## Run (Windows PowerShell)
The six PDFs are in `backend\data`.
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # then add your Gemini API key
python -m app.services.vector_store
uvicorn app.main:app --reload
```
Second terminal:
```powershell
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. API docs: http://127.0.0.1:8000/docs.

## API
`POST /api/chat` with `{"question": "...", "conversation_id": "abc"}` returns `answer`, `sources`, `grounded`.
`DELETE /api/chat/{id}` clears memory. `GET /api/health`.

## Environment variables
`LLM_API_KEY`, `LLM_MODEL`, `VECTOR_DB_PATH`, `FRONTEND_URL`, and optionally `CHUNK_SIZE`, `CHUNK_OVERLAP`, `TOP_K`, `MIN_SIMILARITY`. For a separately hosted UI set `VITE_API_URL`.

## Evaluation
```powershell
cd backend
python -m app.evaluation.evaluate --retrieval-only
python -m app.evaluation.evaluate
```
Check `test_questions.json` against the PDFs and add your own cases. Precision is measured at source-document level and value recall checks expected figures in retrieved text. Review answers in `results.json` by hand for correctness and groundedness. Compare `CHUNK_SIZE`, `TOP_K` and `MIN_SIMILARITY`.

**Results:** _add your measured numbers here._

## Tests
`pytest tests` (from the project root).

## Deploy (Render)
Commit the PDFs, push to GitHub, create a **Web Service** with runtime **Docker**, add `LLM_API_KEY`, and deploy. The index is built into the image, so no persistent disk is needed.

**Live URL:** _add here_

## Limitations and next steps
Conversation memory is lost on restart; scanned PDFs need OCR; the number check cannot detect a correct figure attached to the wrong product. Next: reranker, streaming, persistent history.
