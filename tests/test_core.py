import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).parents[1] / "backend"))
from app.schemas.chat_schema import ChatRequest
from app.services import llm_service
from app.services.chunking import chunk_document
from app.services.preprocessing import clean

def test_clean_keeps_figures():
    assert clean("Fee   is ₹1,00,000 at 3.49%\nPage 2") == "Fee is ₹1,00,000 at 3.49%"

def test_chunk_metadata():
    pages = [{"page": 4, "text": "Section 2: Fees\nForeclosure charge is 3% under PL-FEE-01."}]
    meta = chunk_document("sample_5.pdf", pages)[0]["metadata"]
    assert (meta["page"], meta["section"], meta["policy"]) == (4, "Section 2: Fees", "PL-FEE-01")

def test_blank_question():
    with pytest.raises(ValueError):
        ChatRequest(question="  ")

def test_no_context_abstains():
    assert llm_service.answer("x", []) == (llm_service.NO_ANSWER, [], False)

@pytest.mark.parametrize("reply,ok", [("The charge is 3% [1].", True), ("The charge is 9% [1].", False), ("NOT_FOUND", False)])
def test_grounding(monkeypatch, reply, ok):
    monkeypatch.setattr(llm_service, "_generate", lambda *a: reply)
    chunk = {"text": "Charge is 3%.", "score": 0.8, "metadata": {"source": "sample_5.pdf", "page": 1, "section": "Fees"}}
    assert llm_service.answer("charge?", [chunk])[2] is ok

def test_equal_figures_match():
    assert not llm_service.unsupported_numbers("1% and Rs 1,000 [1]", "1.0% and Rs 1000", "")
