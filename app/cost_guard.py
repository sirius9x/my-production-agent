import redis
import time
from fastapi import HTTPException, Depends
from .config import settings
from .auth import verify_api_key

def get_redis():
    return redis.from_url(settings.REDIS_URL, decode_responses=True)

def check_budget(user_id: str = Depends(verify_api_key)):
    r = get_redis()
    cost = 0.01
    month_key = time.strftime("%Y-%m")
    key = f"budget:{user_id}:{month_key}"
    
    current_spent = r.get(key)
    if current_spent and float(current_spent) + cost > settings.MONTHLY_BUDGET_USD:
        raise HTTPException(status_code=402, detail="Payment Required: Monthly budget exceeded")
    
    r.incrbyfloat(key, cost)
    if not current_spent:
        r.expire(key, 31 * 24 * 60 * 60)
    return None
