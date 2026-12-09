import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

def fetch(page: int) -> str:
    """페이지를 가져오는 척 (완성본 제공) — 3번 페이지만 1초"""
    time.sleep(0.5 if page != 3 else 1.0)
    return f"page-{page} ({threading.current_thread().name})"

print("[1] 작업 10개를 max_workers=3 으로")
start = time.perf_counter()
with ThreadPoolExecutor(max_workers=3, thread_name_prefix="pool") as executor:
    futures = [executor.submit(time.sleep, 0.5) for _ in range(10)]
    for f in futures:
        f.result()
print(f"  ⏱ {time.perf_counter() - start:.2f}초\n")

print("[2] as_completed (끝난 순서)")
with ThreadPoolExecutor(max_workers=5, thread_name_prefix="pool") as executor:
    future_to_page = {executor.submit(fetch, p): p for p in [3, 1, 2, 4, 5]}
    for future in as_completed(future_to_page):
        print(future.result())
print()

print("[3] map (요청 순서)")
with ThreadPoolExecutor(max_workers=5, thread_name_prefix="pool") as executor:
    for result in executor.map(fetch, [3, 1, 2, 4, 5]):
        print(result)
print()

def risky(n: int) -> int:
    if n == 2:
        raise ValueError(f"{n}번 작업 실패")
    return n * 10

print("[4] 예외 처리")
with ThreadPoolExecutor(max_workers=3, thread_name_prefix="pool") as executor:
    futures = {executor.submit(risky, n): n for n in range(1, 5)}
    for future in as_completed(futures):
        n = futures[future]
        try:
            print(f"  {n}번 성공: {future.result()}")
        except ValueError as e:
            print(f"  {n}번 에러 처리: {e}")
