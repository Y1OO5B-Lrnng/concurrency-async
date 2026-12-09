import asyncio
import time

START = time.perf_counter()

def elapsed() -> str:
    """시작 후 몇 초 지났는지 (완성본 제공)"""
    return f"{time.perf_counter() - START:5.2f}s"

# ---------------------------------------------------------------------
# [1] 교재 예제 (완성본 제공) — 실행 결과와 걸린 시간을 먼저 관찰하세요
# ---------------------------------------------------------------------
async def func1():
    print("func1: Start")
    await asyncio.sleep(2)
    print("func1: End")

async def func2():
    print("func2: Start")
    await asyncio.sleep(1)
    print("func2: End")

async def book_example():
    await asyncio.gather(func1(), func2())

# ---------------------------------------------------------------------
# [2] 아침 준비 — 물 끓이기 · 토스트 굽기 · 계란 삶기
# ---------------------------------------------------------------------
async def cook(name: str, seconds: float) -> str:
    print(f"  [{elapsed()}] {name} 시작")
    await asyncio.sleep(seconds)
    print(f"  [{elapsed()}] {name} 끝")
    return f"{name} 완료"

async def run_sequential(jobs: list[tuple[str, float]]) -> list[str]:
    results = []
    for name, seconds in jobs:
        result = await cook(name, seconds)
        results.append(result)
    return results

async def run_concurrent(jobs: list[tuple[str, float]]) -> list[str]:
    coros = [cook(name, seconds) for name, seconds in jobs]
    results = await asyncio.gather(*coros)
    return list(results)

async def run_with_tasks(jobs: list[tuple[str, float]]) -> list[str]:
    tasks = [asyncio.create_task(cook(name, seconds)) for name, seconds in jobs]
    print(f"  [{elapsed()}] 태스크 {len(tasks)}개 등록 — 기다리는 동안 다른 일을 할 수 있음")
    return [await task for task in tasks]

async def blocking_cook(name: str, seconds: float) -> str:
    print(f"  [{elapsed()}] {name} 시작 (블로킹)")
    time.sleep(seconds)
    print(f"  [{elapsed()}] {name} 끝 (블로킹)")
    return f"{name} 완료"

async def run_blocking(jobs: list[tuple[str, float]]) -> list[str]:
    """gather 로 묶어도 blocking_cook 은 하나씩 실행됨 (완성본 제공)"""
    return list(await asyncio.gather(*(blocking_cook(n, s) for n, s in jobs)))

def coroutine_is_not_run() -> str:
    coro = cook("호출만 함", 0)
    kind = type(coro).__name__
    coro.close()
    return kind

# ---------------------------------------------------------------------
# 실행부 (완성본 제공)
# ---------------------------------------------------------------------
JOBS = [("물 끓이기", 3), ("토스트 굽기", 2), ("계란 삶기", 1)]

async def main():
    global START

    print("=" * 60)
    print("[0] async 함수를 await 없이 호출하면? →", coroutine_is_not_run())

    print("=" * 60, "\n[1] 교재 예제 (gather)")
    t = time.perf_counter()
    await book_example()
    print(f"→ 걸린 시간: {time.perf_counter() - t:.2f}초")

    for title, runner in [("[2] 순차 await", run_sequential),
                          ("[3] asyncio.gather", run_concurrent),
                          ("[4] asyncio.create_task", run_with_tasks),
                          ("[5] ❌ async 안의 time.sleep", run_blocking)]:
        print("=" * 60, f"\n{title}")
        START = time.perf_counter()
        results = await runner(JOBS)
        print(f"→ 결과: {results}")
        print(f"→ 걸린 시간: {time.perf_counter() - START:.2f}초")

if __name__ == "__main__":
    asyncio.run(main())
