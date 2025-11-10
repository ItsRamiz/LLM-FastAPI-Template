from fastapi import APIRouter, Depends, Request, HTTPException
from models import ChatIn, ChatOut  # import from models.py
from llm import call_llm
import json

router = APIRouter()

SYSTEM = """You are a service chatbot... (same as above)."""

@router.post("/chat/structured", response_model=ChatOut)
def chat_structured(payload: ChatIn, request: Request):
    user = {
        "task": payload.task,
        "input": payload.input,
        "prompt_version": payload.prompt_version
    }
    try:
        data, meta = call_llm(SYSTEM.replace("<ver>", payload.prompt_version),
                              json.dumps(user),
                              temperature=0.2,
                              max_tokens=(payload.constraints or {}).get("max_tokens", 400))
        # attach logging (request_id, prompt_version, tokens)
        print({
          "event":"llm_call",
          "request_id": request.state.request_id,
          "prompt_version": payload.prompt_version,
          "tokens": meta["tokens"],
          "latency_ms": meta["latency_ms"]
        })
        return data
    except RuntimeError as e:
        raise HTTPException(status_code=422, detail={
            "code":"LLM_VALIDATION_ERROR",
            "message":str(e),
            "request_id": request.state.request_id
        })
