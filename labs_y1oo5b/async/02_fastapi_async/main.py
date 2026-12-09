import asyncio
import time

from fastapi import FastAPI, HTTPException

app = FastAPI(title="비동기 02 - FastAPI async")

FETCH_DELAY = 2.0   # 교재 예제의 fetch_data 대기 시간(초)
DB_DELAY = 1.0      # DB 조회 1번에 걸리는 시간(초)   ※ 테스트는 0.2초로 줄여서 채점

FAKE_USERS = {
    1: {"id": 1, "name": "alice", "grade": "VIP"},
    2: {"id": 2, "name": "bob", "grade": "BASIC"},
}
FAKE_ORDERS = {
    1: [{"order_id": 101, "item": "키보드", "price": 59000},
        {"order_id": 102, "item": "마우스", "price": 29000}],
    2: [],
}
FAKE_POINTS = {1: 1200, 2: 0}

# ---------------------------------------------------------------------
# [1] 교재 예제
# ---------------------------------------------------------------------
async def fetch_data():
    await asyncio.sleep(FETCH_DELAY)
    return {"data": "some_data"}

@app.get("/")
async def read_root():
    data = await fetch_data()
    return {"message": "Hello, World!", "fetched_data": data}

# ---------------------------------------------------------------------
# [2] 비동기 "DB 조회" 함수 3개
# ---------------------------------------------------------------------
async def get_user(user_id: int) -> dict | None:
    await asyncio.sleep(DB_DELAY)
    return FAKE_USERS.get(user_id)

async def get_orders(user_id: int) -> list[dict]:
    """(완성본 제공) TODO 3 과 같은 모양"""
    await asyncio.sleep(DB_DELAY)
    return FAKE_ORDERS.get(user_id, [])

async def get_points(user_id: int) -> int:
    """(완성본 제공)"""
    await asyncio.sleep(DB_DELAY)
    return FAKE_POINTS.get(user_id, 0)

# ---------------------------------------------------------------------
# [3] 순차 await — 약 3초
# ---------------------------------------------------------------------
@app.get("/mypage/{user_id}/sequential")
async def mypage_sequential(user_id: int):
    start = time.perf_counter()
    user = await get_user(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    orders = await get_orders(user_id)
    points = await get_points(user_id)
    return {"user": user, "orders": orders, "points": points,
            "elapsed": round(time.perf_counter() - start, 2)}

# ---------------------------------------------------------------------
# [4] asyncio.gather — 약 1초
# ---------------------------------------------------------------------
@app.get("/mypage/{user_id}")
async def mypage(user_id: int):
    start = time.perf_counter()
    user, orders, points = await asyncio.gather(get_user(user_id), get_orders(user_id), get_points(user_id))
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return {"user": user, "orders": orders, "points": points,
            "elapsed": round(time.perf_counter() - start, 2)}

# ---------------------------------------------------------------------
