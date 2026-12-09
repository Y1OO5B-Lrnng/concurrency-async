import asyncio
import time
from contextlib import asynccontextmanager
from typing import Literal

import httpx
from fastapi import Depends, FastAPI, Request
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------
# 요청 / 응답 모델 (완성본 제공)
# ---------------------------------------------------------------------
class CheckRequest(BaseModel):
    urls: list[str] = Field(min_length=1, max_length=50)
    timeout: float = Field(1.0, gt=0, le=10)
    concurrency: int = Field(5, ge=1, le=20)

class CheckResult(BaseModel):
    url: str
    status: Literal["up", "down", "timeout", "error"]
    code: int | None = None
    ms: int

class CheckResponse(BaseModel):
    results: list[CheckResult]
    summary: dict[str, int]
    elapsed: float

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.client = httpx.AsyncClient()
    yield
    await app.state.client.aclose()

app = FastAPI(title="비동기 05 - Health Check", lifespan=lifespan)

def get_client(request: Request) -> httpx.AsyncClient:
    return request.app.state.client

async def check_one(client: httpx.AsyncClient, url: str, timeout: float,
                    sem: asyncio.Semaphore) -> CheckResult:
    async with sem:
        start = time.perf_counter()
        try:
            resp = await asyncio.wait_for(client.get(url), timeout=timeout)
            status = "up" if resp.status_code < 400 else "down"
            code = resp.status_code
        except (asyncio.TimeoutError, httpx.TimeoutException):
            status, code = "timeout", None
        except httpx.RequestError:
            status, code = "error", None
        ms = int((time.perf_counter() - start) * 1000)
    return CheckResult(url=url, status=status, code=code, ms=ms)

async def check_all(client: httpx.AsyncClient, req: CheckRequest) -> list[CheckResult]:
    sem = asyncio.Semaphore(req.concurrency)
    results = await asyncio.gather(*(check_one(client, url, req.timeout, sem) for url in req.urls))
    return list(results)

def summarize(results: list[CheckResult]) -> dict[str, int]:
    summary = {"up": 0, "down": 0, "timeout": 0, "error": 0}
    for result in results:
        summary[result.status] += 1
    return summary

@app.post("/health-check", response_model=CheckResponse)
async def health_check(req: CheckRequest, client: httpx.AsyncClient = Depends(get_client)):
    start = time.perf_counter()
    results = await check_all(client, req)
    return CheckResponse(results=results, summary=summarize(results),
                         elapsed=round(time.perf_counter() - start, 2))
