import re

def clean(text: str) -> str:
    """Tidy layout noise without touching figures, symbols or headings."""
    text = text.replace("\u00a0", " ").replace("\u25a0", "₹").replace("\ufffd", "₹")
    text = re.sub(r"\bI(?=\d)", "₹", text)                      # ₹ read as "I" in tables
    text = text.replace("**", "")                               # leftover markdown
    text = re.sub(r"(?m)^.*\]\(#[\w-]+\).*$", "", text)          # table-of-contents links
    text = re.sub(r"(?<=[a-z])-\n(?=[a-z])", "", text)          # broken words
    text = re.sub(r"(?im)^\s*page\s+\d+(\s+of\s+\d+)?\s*$", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\n\s*\n+", "\n\n", text).strip()
