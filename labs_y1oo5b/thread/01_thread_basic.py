import threading
import time

def download(name: str, seconds: float) -> None:
    """파일을 내려받는 척하는 함수 (완성본 제공)"""
    t = threading.current_thread()
    print(f"  ▶ {name} 시작   (쓰레드: {t.name})")
    time.sleep(seconds)
    print(f"  ■ {name} 완료   (쓰레드: {t.name})")

# ---------------------------------------------------------------------
# [1] 순차 실행
# ---------------------------------------------------------------------
print("[1] 순차 실행")
start = time.perf_counter()
download("파일A", 1)
download("파일B", 1)
download("파일C", 1)

print(f"  ⏱ 걸린 시간: {time.perf_counter() - start:.2f}초\n")

# ---------------------------------------------------------------------
# [2] 쓰레드 실행
# ---------------------------------------------------------------------
print("[2] 쓰레드 실행")
start = time.perf_counter()
threads = []
for name in ["파일A", "파일B", "파일C"]:
    t = threading.Thread(target=download, args=(name, 1), name=f"worker-{name}")
    t.start()
    threads.append(t)

for t in threads:
    t.join()

print(f"  ⏱ 걸린 시간: {time.perf_counter() - start:.2f}초\n")

# ---------------------------------------------------------------------
# [3] join()을 빼면?
# ---------------------------------------------------------------------
print("[3] join 없이 실행")
t = threading.Thread(target=download, args=("파일D", 0.5), name="worker-파일D")
t.start()
print("  메인: 할 일 끝!")
t.join()
