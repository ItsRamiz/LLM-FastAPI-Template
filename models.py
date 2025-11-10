from pydantic import BaseModel, Field

class ChatIn(BaseModel):
    prompt_version: str = "v1.0"
    task: str
    input: dict
    constraints: dict | None = None

class ChatOut(BaseModel):
    prompt_version: str
    task: str
    answer: str
    confidence: float = Field(ge=0, le=1)
    notes: list[str] = []