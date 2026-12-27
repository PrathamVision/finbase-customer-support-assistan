from pydantic import BaseModel, Field, field_validator

class ChatRequest(BaseModel):
    question: str = Field(max_length=500)
    conversation_id: str = Field(default="default", max_length=64)

    @field_validator("question")
    @classmethod
    def not_blank(cls, v):
        if not v.strip():
            raise ValueError("Question cannot be empty")
        return v.strip()

class Source(BaseModel):
    ref: int
    document: str
    page: int
    section: str
    policy: str
    score: float
    excerpt: str

class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    grounded: bool
