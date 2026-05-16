from fastapi import FastAPI
from app.models import ChatRequest
from app.agent import handle_chat
from app.data_loader import load_catalog

app = FastAPI()


@app.on_event("startup")
def startup():
    load_catalog()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
def chat(req: ChatRequest):
    return handle_chat(req.messages)