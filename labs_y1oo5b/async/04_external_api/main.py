import asyncio
import os
import time
from contextlib import asynccontextmanager

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request

SERVICE_URL = os.environ.get("SERVICE_URL", "http://127.0.0.1:8001")
SERVICE_TIMEOUT = 1.0   # 외부 호출 1건의 최대 대기 시간(초)

ORDERS = {
    1: {"order_id": 1, "user_id": 1, "product_id": 10},
    2: {"order_id": 2, "user_id": 2, "product_id": 20},
    999: {"order_id": 999, "user_id": 1, "product_id": 20},     # 배송 서비스가 응답 안 함
    500: {"order_id": 500, "user_id": 2, "product_id": 10},     # 배송 서비스가 503 에러
}

# ---------------------------------------------------------------------
# (완성본 제공) AsyncClient 를 앱 수명 동안 1개만 만들어 재사용
# ---------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.client = httpx.AsyncClient(base_url=SERVICE_URL, timeout=SERVICE_TIMEOUT)
    yield
    await app.state.client.aclose()

app = FastAPI(title="비동기 04 - 외부 API 동시 호출", lifespan=lifespan)

def get_client(request: Request) -> httpx.AsyncClient:
    """(완성본 제공) 테스트에서는 가짜 클라이언트로 바꿔 끼움"""
    return request.app.state.client

def find_order(order_id: int) -> dict:
    """(완성본 제공)"""
    order = ORDERS.get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

async def fetch_json(client: httpx.AsyncClient, path: str) -> dict:
    resp = await asyncio.wait_for(client.get(path), timeout=SERVICE_TIMEOUT)
    resp.raise_for_status()
    return resp.json()

@app.get("/orders/{order_id}/sequential")
async def order_detail_sequential(order_id: int, client: httpx.AsyncClient = Depends(get_client)):
    start = time.perf_counter()
    order = find_order(order_id)
    user = await fetch_json(client, f"/users/{order['user_id']}")
    product = await fetch_json(client, f"/products/{order['product_id']}")
    shipping = await fetch_json(client, f"/shipping/{order_id}")
    return {"order_id": order_id, "user": user, "product": product, "shipping": shipping,
            "elapsed": round(time.perf_counter() - start, 2)}

@app.get("/orders/{order_id}")
async def order_detail(order_id: int, client: httpx.AsyncClient = Depends(get_client)):
    start = time.perf_counter()
    order = find_order(order_id)
    try:
        user, product, shipping = await asyncio.gather(
        fetch_json(client, f"/users/{order['user_id']}"),
        fetch_json(client, f"/products/{order['product_id']}"),
        fetch_json(client, f"/shipping/{order_id}"),
        )
    except (asyncio.TimeoutError, httpx.TimeoutException):
        raise HTTPException(status_code=504, detail="Upstream timeout")
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Upstream error")
    return {"order_id": order_id, "user": user, "product": product, "shipping": shipping,
            "elapsed": round(time.perf_counter() - start, 2)}

def describe_error(exc: BaseException) -> str:
    """(완성본 제공) 예외 → 짧은 설명"""
    if isinstance(exc, (asyncio.TimeoutError, httpx.TimeoutException)):
        return "timeout"
    if isinstance(exc, httpx.HTTPStatusError):
        return f"HTTP {exc.response.status_code}"
    if isinstance(exc, httpx.RequestError):
        return "connection error"
    return type(exc).__name__

@app.get("/orders/{order_id}/safe")
async def order_detail_safe(order_id: int, client: httpx.AsyncClient = Depends(get_client)):
    start = time.perf_counter()
    order = find_order(order_id)
    names = ("user", "product", "shipping")
    results = await asyncio.gather(
        fetch_json(client, f"/users/{order['user_id']}"),
        fetch_json(client, f"/products/{order['product_id']}"),
        fetch_json(client, f"/shipping/{order_id}"),
        return_exceptions=True,
    )
    body = {"order_id": order_id}
    errors = {}
    for name, result in zip(names, results):
        if isinstance(result, BaseException):
            body[name] = None
            errors[name] = describe_error(result)
        else:
            body[name] = result
    body["errors"] = errors
    body["elapsed"] = round(time.perf_counter() - start, 2)
    return body
