import redis
import time
from fastapi import HTTPException, Depends
from .config import settings
from .auth import verify_api_key

def get_redis():
    return redis.from_url(settings.REDIS_URL, decode_responses=True)

def check_rate_limit(user_id: str = Depends(verify_api_key)):
    r = get_redis()
    now = time.time()
    window_start = now - 60
    key = f"rate_limit:{user_id}"
    
    pipeline = r.pipeline()
    pipeline.zremrangebyscore(key, 0, window_start)
    pipeline.zcard(key)
    pipeline.zadd(key, {str(now): now})
    pipeline.expire(key, 60)
    results = pipeline.execute()
    
    requests_in_window = results[1]
    if requests_in_window >= settings.RATE_LIMIT_PER_MINUTE:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    return None
