import hashlib
import chromadb
from .. import config
from .chunking import chunk_document
from .document_loader import load_pdf
from .embeddings import embed

def collection():
    client = chromadb.PersistentClient(path=config.VECTOR_DB_PATH)
    return client.get_or_create_collection("finbase", metadata={"hnsw:space": "cosine"})

def index_documents():
    """Index new or changed PDFs only (tracked by file + settings hash)."""
    col = collection()
    files = sorted(config.DATA_DIR.glob("*.pdf"))
    if not files:
        raise RuntimeError(f"No PDFs found in {config.DATA_DIR}")
    names = {f.name for f in files}
    for meta in col.get(include=["metadatas"])["metadatas"]:
        if meta["source"] not in names:
            col.delete(where={"source": meta["source"]})
    for path in files:
        settings = f"{config.EMBED_MODEL}{config.CHUNK_SIZE}{config.CHUNK_OVERLAP}".encode()
        digest = hashlib.sha256(path.read_bytes() + settings).hexdigest()
        old = col.get(where={"source": path.name}, include=["metadatas"])["metadatas"]
        if old and old[0].get("hash") == digest:
            continue
        chunks = chunk_document(path.name, load_pdf(path))
        if not chunks:
            raise RuntimeError(f"No text extracted from {path.name}")
        col.delete(where={"source": path.name})
        col.add(ids=[c["id"] for c in chunks], documents=[c["text"] for c in chunks],
                embeddings=embed([c["text"] for c in chunks]),
                metadatas=[{**c["metadata"], "hash": digest} for c in chunks])
        print(f"Indexed {path.name}: {len(chunks)} chunks")
    return col.count()

if __name__ == "__main__":
    print("Total chunks:", index_documents())
