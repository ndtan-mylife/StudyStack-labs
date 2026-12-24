"""Số dư ví, có cache Redis. Chạy: uvicorn app:app --app-dir o03 --port 8000"""
import asyncio

import redis.asyncio as redis
from fastapi import FastAPI, Response

app = FastAPI()
cache = redis.Redis(host="127.0.0.1", port=56379, decode_responses=True)  # TODO việc 1: chưa có timeout


async def from_db(uid: int) -> str:
    await asyncio.sleep(0.03)  # database chậm hơn cache
    return str(uid * 1000)


@app.get("/balance/{uid}")
async def balance(uid: int, res: Response):
    # TODO việc 2 và 3: Redis lỗi thì đọc database; lỗi liên tiếp thì tạm thôi hỏi Redis
    v = await cache.get(f"bal:{uid}")
    res.headers["x-source"] = "cache" if v else "db"
    if not v:
        v = await from_db(uid)
        await cache.set(f"bal:{uid}", v, ex=60)
    return {"balance": int(v)}
