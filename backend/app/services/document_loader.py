from collections import Counter
import pymupdf
from .preprocessing import clean

def _table_text(page) -> str:
    """Rewrite each table row as 'Header: value' so columns stay linked."""
    lines = []
    for table in page.find_tables().tables:
        rows = [[" ".join((c or "").split()) for c in r] for r in table.extract()]
        if len(rows) < 2:
            continue
        head = rows[0]
        lines += ["; ".join(f"{h}: {v}" for h, v in zip(head, r) if v) for r in rows[1:]]
    return "\n".join(lines)

def load_pdf(path):
    with pymupdf.open(path) as doc:
        raw = [p.get_text("text", sort=True) for p in doc]
        tables = [_table_text(p) for p in doc]
    # lines repeated on most pages are running headers/footers
    seen = Counter(l.strip() for t in raw for l in set(t.splitlines()) if l.strip())
    repeated = {l for l, n in seen.items() if len(raw) > 2 and n > 0.7 * len(raw)}
    pages = []
    for number, (text, table) in enumerate(zip(raw, tables), 1):
        body = "\n".join(l for l in text.splitlines() if l.strip() not in repeated)
        if table:
            body += "\n\nTable rows:\n" + table
        pages.append({"page": number, "text": clean(body)})
    return pages
