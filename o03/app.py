"""Wallet balance with a Redis cache. Run: uvicorn app:app --app-dir o03 --port 8000"""
import asyncio

import redis.asyncio as redis
from fastapi import FastAPI, Response

app = FastAPI()
cache = redis.Redis(host="127.0.0.1", port=56379, decode_responses=True)  # TODO task 1: no timeout yet


async def from_db(uid: int) -> str:
    await asyncio.sleep(0.03)  # the database is slower than the cache
    return str(uid * 1000)


@app.get("/balance/{uid}")
async def balance(uid: int, res: Response):
    # TODO tasks 2 and 3: read the database when Redis fails; stop asking Redis for a while after repeated failures
    v = await cache.get(f"bal:{uid}")
    res.headers["x-source"] = "cache" if v else "db"
    if not v:
        v = await from_db(uid)
        await cache.set(f"bal:{uid}", v, ex=60)
    return {"balance": int(v)}
