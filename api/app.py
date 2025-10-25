import os
import shortuuid
import redis
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

app = FastAPI(title="ShortyLink API")

REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PASSWORD = os.getenv('REDIS_PASSWORD', None)

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=6379,
    password=REDIS_PASSWORD,
    decode_responses=True
)

class URLRequest(BaseModel):
    long_url: HttpUrl

class URLResponse(BaseModel):
    short_url: str
    short_code: str
    long_url: str

@app.get("/")
def read_root():
    return {"message": "ShortyLink API - URL Shortener Service"}

@app.get("/health")
def health_check():
    try:
        redis_client.ping()
        return {"status": "healthy", "redis": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "redis": "disconnected", "error": str(e)}

@app.post("/api/links", response_model=URLResponse)
async def create_short_link(url_request: URLRequest):
    try:
        short_code = shortuuid.ShortUUID().random(length=7)
        
        while redis_client.exists(f"url:{short_code}"):
            short_code = shortuuid.ShortUUID().random(length=7)
        
        long_url = str(url_request.long_url)
        redis_client.set(f"url:{short_code}", long_url)
        redis_client.set(f"clicks:{short_code}", 0)
        
        short_url = f"http://shortylink.local/{short_code}"
        
        return URLResponse(
            short_url=short_url,
            short_code=short_code,
            long_url=long_url
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create short link: {str(e)}")

@app.get("/{short_code}")
async def redirect_to_long_url(short_code: str):
    try:
        long_url = redis_client.get(f"url:{short_code}")
        
        if not long_url:
            raise HTTPException(status_code=404, detail="Short link not found")
        
        redis_client.incr(f"clicks:{short_code}")
        
        return RedirectResponse(url=long_url, status_code=302)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Redirect failed: {str(e)}")

@app.get("/stats/{short_code}")
async def get_link_stats(short_code: str):
    try:
        long_url = redis_client.get(f"url:{short_code}")
        
        if not long_url:
            raise HTTPException(status_code=404, detail="Short link not found")
        
        clicks = redis_client.get(f"clicks:{short_code}") or 0
        
        return {
            "short_code": short_code,
            "long_url": long_url,
            "clicks": int(clicks)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")
