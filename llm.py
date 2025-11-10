import os, json, time, backoff
from pydantic import ValidationError
from jsonschema import validate, ValidationError as SchemaError
from httpx import Timeout, HTTPError
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

SCHEMA = {
  "type": "object",
  "required": ["prompt_version", "task", "answer", "confidence"],
  "properties": {
    "prompt_version": { "type": "string" },
    "task": { "type": "string", "enum": ["faq_answer","intake","escalation"] },
    "answer": { "type": "string", "minLength": 1 },
    "confidence": { "type": "number", "minimum": 0, "maximum": 1 },
    "notes": { "type": "array", "items": { "type": "string" } }
  },
  "additionalProperties": "false"
}

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
TIMEOUT = Timeout(10.0, connect=5.0)



@backoff.on_exception(backoff.expo, (HTTPError, RuntimeError), max_tries=3)
def call_llm(system_msg: str, user_msg: str, temperature=0.2, max_tokens=400):
    t0 = time.time()
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=temperature,
        max_tokens=max_tokens,
        messages=[{"role":"system","content":system_msg},
                  {"role":"user","content":user_msg}],
        timeout=TIMEOUT
    )
    usage = resp.usage  # prompt_tokens, completion_tokens, total_tokens
    raw = resp.choices[0].message.content.strip()

    # enforce single JSON object
    try:
        data = json.loads(raw)
        validate(instance=data, schema=SCHEMA)
    except (json.JSONDecodeError, SchemaError) as e:
        raise RuntimeError(f"LLM output invalid: {e}")

    meta = {
        "latency_ms": int((time.time()-t0)*1000),
        "tokens": getattr(usage, "total_tokens", None)
    }
    return data, meta




