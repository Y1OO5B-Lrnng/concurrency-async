import asyncio
import threading
import time

from fastapi import FastAPI

app = FastAPI(title="쓰레드 실습 07")

def thread_name() -> str:
    """(완성본 제공) 워커 쓰레드는 이름이 같아서 ID 끝자리를 붙여 구분"""
    t = threading.current_thread()
    return f"{t.name} #{t.ident % 10000}"

@app.get("/sync")
def sync_endpoint():
    time.sleep(1)
    return {"type": "def + time.sleep", "thread": thread_name()}

@app.get("/async-block")
async def async_block():
    time.sleep(1)
    return {"type": "async def + time.sleep", "thread": thread_name()}

@app.get("/async-ok")
async def async_ok():
    await asyncio.sleep(1)
    return {"type": "async def + await asyncio.sleep", "thread": thread_name()}
