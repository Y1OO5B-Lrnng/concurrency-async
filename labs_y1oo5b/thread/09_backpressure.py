import queue, threading, time

buf: queue.Queue = queue.Queue(maxsize=3)   # 최대 3개까지만 쌓임
t0 = time.perf_counter()
def ts(): return f"{time.perf_counter() - t0:4.1f}s"

def fast_producer():
    for i in range(1, 7):
        buf.put(i)                          # 꽉 차면 자리가 날 때까지 기다림
        print(f"  {ts()} 생산 {i}  (큐 크기 {buf.qsize()})")
    buf.put(None)                           # 종료 신호

def slow_consumer():
    while (item := buf.get()) is not None:  # None 이 나올 때까지 반복
        time.sleep(0.5)                     # 소비가 느림
        print(f"  {ts()}          소비 {item}")

p = threading.Thread(target=fast_producer); c = threading.Thread(target=slow_consumer)
p.start(); c.start(); p.join(); c.join()
