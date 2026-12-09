import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

def io_task(_: int) -> None:
    time.sleep(0.5)

def cpu_task(_: int) -> int:
    return sum(i * i for i in range(8_000_000))

def measure(label: str, func, runner: str) -> float:
    start = time.perf_counter()
    if runner == "순차":
        for i in range(4):
            func(i)
    elif runner == "쓰레드":
        with ThreadPoolExecutor(max_workers=4) as ex:
            list(ex.map(func, range(4)))
    else:
        with ProcessPoolExecutor(max_workers=4) as ex:
            list(ex.map(func, range(4)))
    sec = time.perf_counter() - start
    print(f"  {label:<4} {runner:<5}: {sec:.2f}초")
    return sec

# ⚠️ Windows에서 ProcessPoolExecutor를 쓰려면 반드시 이 블록 안에서 실행 (지우지 마세요)
if __name__ == "__main__":
    print("[1] I/O 작업")
    a = measure("I/O", io_task, "순차")
    b = measure("I/O", io_task, "쓰레드")
    print(f"  → 쓰레드가 {a / b:.1f}배 빠름\n")

    print("[2] CPU 작업")
    a = measure("CPU", cpu_task, "순차")
    b = measure("CPU", cpu_task, "쓰레드")
    c = measure("CPU", cpu_task, "프로세스")
    print(f"  → 쓰레드 {a / b:.1f}배 / 프로세스 {a / c:.1f}배")
