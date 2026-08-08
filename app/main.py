from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from app import rag

app = FastAPI(title="LLM RAG Gateway")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class Query(BaseModel):
    question: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/metrics")
def prometheus_metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/query")
def query(q: Query):
    try:
        return rag.answer(q.question)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


@app.post("/query-baseline")
def query_baseline(q: Query):
    try:
        return rag.answer_baseline(q.question)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e)}