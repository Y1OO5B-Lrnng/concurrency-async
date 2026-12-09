import threading
import time

class BankAccount:
    def __init__(self, balance: int):
        self.balance = balance
        self.lock = threading.Lock()

    def withdraw_unsafe(self, amount: int) -> bool:
        if self.balance >= amount:
            time.sleep(0.01)
            self.balance -= amount
            return True
        return False

    def withdraw_safe(self, amount: int) -> bool:
        with self.lock:
            if self.balance >= amount:
                time.sleep(0.01)
                self.balance -= amount
                return True
            return False

def run(method_name: str) -> None:
    """5명의 고객이 동시에 출금 (완성본 제공)"""
    account = BankAccount(100)
    success = []

    def customer(name: str) -> None:
        if getattr(account, method_name)(100):
            success.append(name)

    threads = [threading.Thread(target=customer, args=(f"고객{i}",)) for i in range(1, 6)]
    for t in threads: t.start()
    for t in threads: t.join()
    print(f"  출금 성공: {len(success)}명 {success}")
    print(f"  최종 잔액: {account.balance}원\n")

print("[1] Lock 없음 (withdraw_unsafe)")
run("withdraw_unsafe")

print("[2] Lock 사용 (withdraw_safe)")
run("withdraw_safe")

counter = 0
counter_lock = threading.Lock()

def add_million() -> None:
    global counter
    for _ in range(1_000_000):
        with counter_lock:
            counter += 1

print("[3] counter += 1 (Lock으로 보호)")
threads = [threading.Thread(target=add_million) for _ in range(4)]
for t in threads: t.start()
for t in threads: t.join()
print(f"  counter = {counter:,} (기대값 4,000,000)")
