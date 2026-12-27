from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from . import config
from .routes import chat
from .services.vector_store import index_documents

@asynccontextmanager
async def lifespan(app):
    index_documents()  # skips unchanged files
    yield

app = FastAPI(title="FinBase Customer Support Assistant", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=[config.FRONTEND_URL],
                   allow_methods=["*"], allow_headers=["*"])
app.include_router(chat.router)

@app.get("/api/health")
def health():
    return {"status": "ok"}

DIST = config.BASE.parent / "frontend" / "dist"
if DIST.exists():  # production: one service serves API and UI
    app.mount("/", StaticFiles(directory=DIST, html=True), name="ui")
