"""Số dư ví, có cache Redis, có timeout, dự phòng và ngắt mạch. Chạy: uvicorn solution:app --app-dir o03 --port 8000"""
import asyncio
import time

import redis.asyncio as redis
from fastapi import FastAPI, Response
from redis.backoff import NoBackoff
from redis.asyncio.retry import Retry

app = FastAPI()
# retry 0 lần: thử lại một cache đang ốm chỉ làm người dùng chờ lâu hơn
cache = redis.Redis(host="127.0.0.1", port=56379, decode_responses=True,
                    socket_timeout=0.1, socket_connect_timeout=0.1, retry=Retry(NoBackoff(), 0))
fails, open_until = 0, 0.0


async def ask(call):
    """Gọi Redis; hỏng thì trả None. Hỏng 3 lần liên tiếp thì 2 giây sau mới hỏi lại."""
    global fails, open_until
    if time.monotonic() < open_until:
        return None
    try:
        v = await call()
        fails = 0
        return v
    except (redis.RedisError, OSError):
        fails += 1
        if fails >= 3:
            open_until = time.monotonic() + 2
        return None


async def from_db(uid: int) -> str:
    await asyncio.sleep(0.03)  # database chậm hơn cache
    return str(uid * 1000)


@app.get("/balance/{uid}")
async def balance(uid: int, res: Response):
    v = await ask(lambda: cache.get(f"bal:{uid}"))
    res.headers["x-source"] = "cache" if v else "db"
    if not v:
        v = await from_db(uid)
        await ask(lambda: cache.set(f"bal:{uid}", v, ex=60))
    return {"balance": int(v)}
