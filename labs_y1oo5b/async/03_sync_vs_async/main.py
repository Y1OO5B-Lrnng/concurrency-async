import asyncio
import threading
import time

from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool

app = FastAPI(title="비동기 03 - def vs async def")

SLEEP = 1.0     # "외부 작업" 1번에 걸리는 시간(초)   ※ 테스트는 0.2초로 줄여서 채점

def info(kind: str, start: float) -> dict:
    """응답 공통 형식 — 어떤 쓰레드에서 실행됐는지도 함께 (완성본 제공)"""
    return {
        "type": kind,
        "elapsed_time": round(time.perf_counter() - start, 3),
        "thread": threading.current_thread().name,
    }

@app.get("/sync")
def read_sync_item():
    start = time.perf_counter()
    time.sleep(SLEEP)
    return info("sync", start)

@app.get("/async")
async def read_async_item():
    start = time.perf_counter()
    await asyncio.sleep(SLEEP)
    return info("async", start)

@app.get("/blocking")
async def read_blocking_item():
    start = time.perf_counter()
    time.sleep(SLEEP)
    return info("blocking", start)

@app.get("/fixed")
async def read_fixed_item():
    start = time.perf_counter()
    await run_in_threadpool(time.sleep, SLEEP)
    return info("fixed", start)

# ---------------------------------------------------------------------
