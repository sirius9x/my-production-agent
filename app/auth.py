from fastapi import Header, HTTPException, Body
from .config import settings

def verify_api_key(x_api_key: str = Header(...), user_id: str = Body(...)):
    if x_api_key != settings.AGENT_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return user_id
