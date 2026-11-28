import os
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title="AI Summarizer")
Instrumentator().instrument(app).expose(app, endpoint="/metrics")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")


class SummarizeRequest(BaseModel):
    text: str


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.post("/summarize")
async def summarize(req: SummarizeRequest):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise HTTPException(503, "GROQ_API_KEY not configured")
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(
            GROQ_URL,
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": "Summarize the text in 3 bullet points."},
                    {"role": "user", "content": req.text[:4000]},
                ],
            },
        )
    if r.status_code != 200:
        raise HTTPException(502, "LLM provider error")
    return {"summary": r.json()["choices"][0]["message"]["content"]}