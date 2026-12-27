import re
from .. import config

HEADING = re.compile(r"^(?:(?:section|chapter|part)\s+\d+\b.*|\d{1,2}(?:\.\d{1,2})*\.?\s+[A-Z][^.?!]{3,90}|FAQ.{0,90})$", re.I)
FAQ = re.compile(r"^Q\d{3}:")
SUB = re.compile(r"^\d{1,2}\.\d")
CODE = re.compile(r"\b[A-Z]{2,}(?:-[A-Z0-9]+)+\b")

def _split(text):
    size, overlap = config.CHUNK_SIZE, config.CHUNK_OVERLAP
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):  # prefer a paragraph, line or sentence boundary
            for sep in ("\n\n", "\n", ". ", " "):
                cut = text.rfind(sep, start + size // 2, end)
                if cut != -1:
                    end = cut + len(sep)
                    break
        yield text[start:end].strip()
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)

def chunk_document(source, pages):
    chunks, section, parent = [], "General", "General"
    for p in pages:
        blocks, current = [], []
        for line in p["text"].splitlines():
            text = line.strip()
            heading = HEADING.match(text) and not text.endswith(".")
            if heading or FAQ.match(text):
                if current:
                    blocks.append((section, "\n".join(current)))
                current = []
                if FAQ.match(text):
                    section = f"{parent} > {text[:4]}"
                elif SUB.match(text):
                    section = f"{parent} > {text}"
                else:
                    section = parent = text
            current.append(line)
        blocks.append((section, "\n".join(current)))
        for name, block in blocks:
            for piece in _split(block):
                if len(piece) < 30:
                    continue
                chunks.append({
                    "id": f"{source}-{len(chunks)}",
                    "text": piece if piece.startswith(name) else f"{name}\n{piece}",
                    "metadata": {"source": source, "page": p["page"], "section": name,
                                 "category": config.CATEGORIES.get(source, "Other"),
                                 "policy": ", ".join(dict.fromkeys(CODE.findall(piece)))},
                })
    return chunks
