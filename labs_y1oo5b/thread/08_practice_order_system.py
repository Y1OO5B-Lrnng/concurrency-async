import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

class Store:
    def __init__(self, stock: int):
        self.stock = stock
        self.lock = threading.Lock()

    def order(self, order_id: int, delay: float, use_lock: bool = True) -> tuple:
        if use_lock:
            with self.lock:
                return self._process(order_id, delay)
        return self._process(order_id, delay)

    def _process(self, order_id: int, delay: float) -> tuple:
        name = threading.current_thread().name
        if self.stock > 0:
            time.sleep(delay)
            self.stock -= 1
            return (order_id, "성공", name)
        return (order_id, "품절", name)

def run(use_lock: bool) -> None:
    random.seed(42)                       # 매번 같은 결과가 나오도록 고정 (지우지 마세요)
    delays = [random.uniform(0.1, 0.3) for _ in range(20)]
    store = Store(15)

    start = time.perf_counter()
    results = []
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(store.order, i, delays[i - 1], use_lock) for i in range(1, 21)]
        for future in as_completed(futures):
            results.append(future.result())
    sec = time.perf_counter() - start

    ok = sum(1 for r in results if r[1] == "성공")
    print(f"  성공 {ok} · 품절 {len(results) - ok} · 남은 재고 {store.stock} · {sec:.2f}초")

print("[1] Lock 사용")
run(use_lock=True)

print("[2] Lock 없음 (비교용)")
run(use_lock=False)

class FastStore(Store):
    """도전: Lock 안에서는 재고 확인 + 차감(예약)만, 결제 확인(sleep)은 Lock 밖에서"""

    def order(self, order_id: int, delay: float, use_lock: bool = True) -> tuple:
        name = threading.current_thread().name
        with self.lock:
            if self.stock <= 0:
                return (order_id, "품절", name)
            self.stock -= 1    # 먼저 차감해서 자리를 예약함
        time.sleep(delay)    # 결제 확인은 Lock 밖이라 5개 쓰레드가 같이 기다림
        return (order_id, "성공", name)

def run_fast() -> None:
    random.seed(42)
    delays = [random.uniform(0.1, 0.3) for _ in range(20)]
    store = FastStore(15)
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(store.order, i, delays[i - 1]) for i in range(1, 21)]
        results = [f.result() for f in as_completed(futures)]
    sec = time.perf_counter() - start
    ok = sum(1 for r in results if r[1] == "성공")
    print(f"  성공 {ok} · 품절 {len(results) - ok} · 남은 재고 {store.stock} · {sec:.2f}초")

print("[3] 도전: Lock 안에서 예약만")
run_fast()
