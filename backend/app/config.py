import os
from pathlib import Path
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parents[1]
load_dotenv(BASE / ".env")

DATA_DIR = BASE / "data"
VECTOR_DB_PATH = str(BASE / os.getenv("VECTOR_DB_PATH", "vector_store"))
API_KEY = os.getenv("LLM_API_KEY", "").strip().replace("your_api_key", "")
MODEL = os.getenv("LLM_MODEL", "gemini-3.5-flash-lite")
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 700))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 100))
TOP_K = int(os.getenv("TOP_K", 10))
MIN_SIMILARITY = float(os.getenv("MIN_SIMILARITY", 0.30))
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
CATEGORIES = {f"sample_{i}.pdf": c for i, c in enumerate(
    ["Fixed Deposits & Wealth", "Payments & UPI", "Credit Cards",
     "Savings & Banking", "Personal Loans", "KYC & Security"], 1)}
