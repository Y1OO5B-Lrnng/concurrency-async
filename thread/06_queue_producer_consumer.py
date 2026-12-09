import queue
import threading
import time

orders: queue.Queue = queue.Queue()     # 내부에 Lock이 있어 여러 쓰레드가 안전하게 사용
done_log = []
log_lock = threading.Lock()

def cook() -> None:
    """소비자"""
    name = threading.current_thread().name
    while True:
        order = orders.get()
        if order is None:
            orders.task_done()
            break
        time.sleep(0.3)
        with log_lock:
            done_log.append((order, name))
        print(f"  🍳 {name}: {order} 완료")
        orders.task_done()

def take_orders() -> None:
    """생산자"""
    for i in range(1, 10):
        order = f"주문{i}"
        orders.put(order)
        print(f"  📝 {order} 접수")

start = time.perf_counter()
chefs = []
for i in range(1, 4):
    t = threading.Thread(target=cook, name=f"요리사{i}")
    t.start()
    chefs.append(t)

take_orders()
orders.join()
for _ in chefs:
    orders.put(None)
for t in chefs:
    t.join()

print(f"\n  처리한 주문 {len(done_log)}개  ⏱ {time.perf_counter() - start:.2f}초")
