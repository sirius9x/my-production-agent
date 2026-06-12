from fastapi import FastAPI, Depends, HTTPException, Body
from .config import settings
from .auth import verify_api_key
from .rate_limiter import check_rate_limit
from .cost_guard import check_budget
import redis
import sys
import signal

app = FastAPI()

r = redis.from_url(settings.REDIS_URL, decode_responses=True)

def handle_sigterm(signum, frame):
    print("Received SIGTERM, shutting down gracefully...")
    sys.exit(0)

signal.signal(signal.SIGTERM, handle_sigterm)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/ready")
def ready():
    try:
        r.ping()
        return {"status": "ready"}
    except redis.ConnectionError:
        raise HTTPException(status_code=503, detail="Redis connection failed")

@app.post("/ask")
def ask(
    question: str = Body(...), # Dùng Body để curl có JSON body truyền vào được map với question
    user_id: str = Depends(verify_api_key),
    _rate_limit: None = Depends(check_rate_limit),
    _budget: None = Depends(check_budget)
):
    # 1. Get conversation history from Redis
    history_key = f"history:{user_id}"
    history = r.lrange(history_key, 0, -1)
    
    # 2. Call LLM
    answer = f"Mock LLM answer to '{question}'"
    
    # 3. Save to Redis
    r.rpush(history_key, f"Q: {question}")
    r.rpush(history_key, f"A: {answer}")
    r.expire(history_key, 3600)
    
    # 4. Return response
    return {
        "question": question, 
        "answer": answer, 
        "history_length": len(history) + 2
    }
