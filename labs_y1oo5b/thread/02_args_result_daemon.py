import threading
import time

def greet(name: str, times: int = 1, mark: str = "!") -> None:
    for _ in range(times):
        print(f"  안녕, {name}{mark}")

print("[1] args / kwargs")
t = threading.Thread(target=greet, args=("철수",), kwargs={"times": 2, "mark": "~"})
t.start()
t.join()
print()

def square(n: int, results: dict) -> None:
    time.sleep(0.2)
    results[n] = n * n          # Thread는 return 값을 돌려주지 않으므로 dict에 기록

print("[2] 결과 받기")
results = {}
threads = [threading.Thread(target=square, args=(n, results)) for n in range(1, 6)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(f"  결과: {dict(sorted(results.items()))}\n")

class Counter(threading.Thread):
    def __init__(self, label: str, n: int):
        # ① super().__init__(name=f"counter-{label}")   ← 부모 초기화 필수
        # ② self.n = n, self.total = 0
        super().__init__(name=f"counter-{label}")
        self.n = n
        self.total = 0

    def run(self) -> None:
        # ③ 1부터 self.n까지 self.total에 더하기 (반복마다 time.sleep(0.01))
        #    ※ start()를 호출하면 run()이 새 쓰레드에서 실행됨 (run()을 직접 부르면 X)
        for i in range(1, self.n + 1):
            self.total += i
            time.sleep(0.01)

print("[3] 클래스 쓰레드")
counters = [Counter("A", 10), Counter("B", 100)]
for c in counters:
    c.start()
for c in counters:
    c.join()
for c in counters:
    print(f"  {c.name}: {c.total}")
print()

def heartbeat() -> None:
    n = 0
    while True:
        n += 1
        print(f"  ♥ heartbeat {n}")
        time.sleep(0.3)

print("[4] 데몬 쓰레드")
hb = threading.Thread(target=heartbeat, daemon=True, name="heartbeat")
hb.start()
time.sleep(1)
print("  메인 종료 → 데몬 쓰레드도 함께 종료")
