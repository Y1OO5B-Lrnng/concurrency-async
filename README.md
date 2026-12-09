# concurrency-async

> 7. AI 서비스 백엔드 개발 › 3-3 -3 async · 2026-12-07
> 실습 원본: [thatzcool/AIservice-fastapi_basic](https://github.com/thatzcool/AIservice-fastapi_basic) `step_thread/`, `step_async/student/`

- 쓰레드, Lock, 쓰레드 풀, 큐에서 시작해 asyncio 코루틴과 FastAPI의 def, async def 실행 방식까지 여러 일을 동시에 처리하는 법을 실험한 실습.
- 기다리는 시간을 겹쳐서 줄이는 방법과, 겹칠 때 데이터가 틀어지거나 서버가 멈추는 경우를 직접 보고 피하는 것이 목표.

## 폴더 구조

| 폴더 | 실습 내용 |
|---|---|
| labs_y1oo5b/thread/01_thread_basic.py | • `threading.Thread(target=...)`, `start`, `join`<br>• 다운로드 3개를 순차 3초 → 쓰레드 1초 |
| labs_y1oo5b/thread/02_args_result_daemon.py | • `args`로 인자 넘기기, 결과를 dict 칸에 따로 받기<br>• `Thread` 상속 클래스, 데몬 쓰레드 |
| labs_y1oo5b/thread/03_race_condition_lock.py | • 은행 출금과 `counter += 1`로 경쟁 상태 만들기<br>• `with lock:`으로 막기 |
| labs_y1oo5b/thread/04_gil_cpu_vs_io.py | • CPU 작업과 I/O 작업을 순차, 쓰레드, 프로세스로 비교 (GIL) |
| labs_y1oo5b/thread/05_threadpool_executor.py | • `ThreadPoolExecutor`의 `submit`, `as_completed`, `map`, 예외 처리 |
| labs_y1oo5b/thread/06_queue_producer_consumer.py | • `queue.Queue`로 손님(생산자)과 요리사(소비자) 3명<br>• `task_done`, `join`, 종료 신호 `None` |
| labs_y1oo5b/thread/07_fastapi_threadpool | • FastAPI `def` + `time.sleep`, `async def` + `time.sleep`, `async def` + `await asyncio.sleep` 비교<br>• `client.py`: 동시 요청 5개 (강사 제공) |
| labs_y1oo5b/thread/08_practice_order_system.py | • 종합 과제: 재고 15개에 주문 20건 동시, Lock 유무 비교<br>• 도전: Lock 안에서 예약만 해서 4배 빠르게 |
| labs_y1oo5b/thread/09_backpressure.py | • `Queue(maxsize=3)`로 빠른 생산자를 느린 소비자에 맞추기 (수업 공지 코드) |
| labs_y1oo5b/thread/10_corutine.py | • 06 생산자, 소비자를 `asyncio.Queue`와 코루틴 3개로 바꾼 것 |
| labs_y1oo5b/async/01_coroutine_basics | • 아침 준비(물, 토스트, 계란)로 순차 await, `gather`, `create_task`, async 안의 `time.sleep` 비교 |
| labs_y1oo5b/async/02_fastapi_async | • 마이페이지 조회 3개를 순차 3초 → `gather` 1초 |
| labs_y1oo5b/async/03_sync_vs_async | • `/sync`, `/async`, `/blocking`, `/fixed`(`run_in_threadpool`)<br>• `bench.py`: 순차 10, 동시 10, 동시 50 측정 (강사 제공) |
| labs_y1oo5b/async/04_external_api | • `httpx.AsyncClient`로 외부 API 3개 동시 호출, `wait_for` 타임아웃<br>• 하나라도 실패하면 504, 502 / `return_exceptions=True`로 부분 실패 허용<br>• `services.py`: 외부 서비스 흉내 서버 (강사 제공) |
| labs_y1oo5b/async/05_practice_health_check | • 종합 과제: URL 여러 개를 `Semaphore`로 개수를 제한해 동시에 점검<br>• up, down, timeout, error 집계 |

각 async 폴더의 `test_main.py`는 강사가 준 채점 테스트.

### 폴더 사이 관계

코드 의존 (실선: import, 굵은 선: 같은 구조 옮김)

```mermaid
flowchart LR
    subgraph T["thread"]
        T01["01 Thread"] ==> T02["02 args, 결과"] ==> T03["03 Lock"]
        T03 ==> T05["05 ThreadPoolExecutor"]
        T03 ==> T08["08 주문 과제"]
        T05 ==> T08
        T04["04 GIL"]
        T06["06 Queue"] ==> T09["09 backpressure"]
        T06 ==>|쓰레드 → 코루틴| T10["10 asyncio.Queue"]
        T07["07 FastAPI def vs async def"]
    end
    subgraph A["async"]
        A01["01 코루틴"] ==> A02["02 FastAPI gather"]
        A03["03 sync vs async"]
        A04M["04 main.py"] -->|HTTP| A04S["04 services.py"]
        A04M ==>|AsyncClient, 타임아웃| A05M["05 main.py"]
        A05M -->|HTTP| A05S["05 services.py"]
    end
    T07 ==>|같은 비교를 넓힘| A03
    T10 ==> A01
```

실행할 때 접속 (점선 라벨: 포트)

```mermaid
flowchart LR
    P["python 01~06, 08~10 .py"]
    C7["07 client.py"] -.->|8000| S7["07 main:app"]
    B3["03 bench.py"] -.->|8000| S3["03 main:app"]
    U["Postman, /docs"] -.->|8000| M4["04 main:app"] -.->|8001| V4["04 services:app"]
    U -.->|8000| M5["05 main:app"] -.->|8001| V5["05 services:app"]
    PT["pytest (async 각 폴더)"] --> TC["TestClient, 가짜 클라이언트<br>서버 안 띄워도 됨"]
```

- 폴더끼리 서로 import하지 않음. 같은 폴더 안 `main.py`만 `services.py`를 HTTP로 부름.
- 서버를 쓰는 lab은 모두 8000(외부 서비스는 8001)이라 한 번에 하나씩 켬.
- DB는 쓰지 않음. 외부 작업은 모두 `sleep`과 흉내 서버로 대신함.

## [이론 요약](https://claude.ai/artifact/NGH1hQfe4Hz85TfHEHD6Qg)

### 프로세스와 스레드

- 프로세스: 실행 중인 프로그램 하나. 메모리(코드, 데이터, 힙)를 따로 가짐
- 스레드: 한 프로세스 안에서 따로 실행되는 작업 흐름
    - 같은 프로세스의 스레드끼리 메모리(전역 변수, 객체)를 같이 씀. 스택만 따로
        - 그래서 결과를 주고받기 쉽지만, 같은 값을 동시에 고치면 틀어짐 (경쟁 상태)
- `threading.Thread(target=함수, args=(값,))` → `start()`로 출발 → `join()`으로 끝날 때까지 기다림
    - `target=download()`처럼 괄호를 붙이면 메인 스레드에서 먼저 실행해 버림
    - `join()`을 빼면 메인이 기다리지 않고 다음 줄로 감
- 데몬 쓰레드(`daemon=True`): 메인이 끝나면 기다리지 않고 같이 끝남
    - 모니터링, heartbeat처럼 끊겨도 되는 뒷일에만 씀
- 스레드 상태: 생성 → 실행 대기 → 실행 → 대기(I/O, sleep, Lock) → 종료. 어느 스레드를 실행할지는 OS가 정함

### 경쟁 상태와 Lock

- 경쟁 상태(race condition): 여러 스레드가 같은 값을 읽고 고치는 사이에 끼어들어 결과가 틀어지는 것
    - `counter += 1`도 읽기, 더하기, 쓰기 세 단계라 중간에 끼어들 수 있음
    - "확인 → 처리 → 차감" 사이에 시간이 걸리면(sleep, 결제 확인) 틈이 커짐
        - 03 은행 출금, 08 재고가 음수가 되는 경우
- `lock = threading.Lock()` → `with lock:` 안은 한 번에 한 스레드만 들어감
    - Lock 안에는 꼭 필요한 부분(확인 + 차감)만 넣음
        - 오래 걸리는 일까지 넣으면 스레드가 여러 개여도 사실상 한 명씩 처리됨 (08 도전)
- 지금 돌려서 맞게 나와도 안전한 것은 아님. 틈이 작아 우연히 안 겹친 것일 수 있음

### GIL과 CPU-bound, I/O-bound

- GIL(Global Interpreter Lock): CPython에서 한 번에 한 스레드만 Python 코드를 실행하게 하는 잠금
- CPU-bound(계산이 대부분): 스레드를 늘려도 GIL 때문에 번갈아 돌 뿐이라 빨라지지 않음
    - 여러 코어를 쓰려면 프로세스(`multiprocessing`, `ProcessPoolExecutor`)
        - Windows는 새 프로세스가 파일을 다시 import해서 `if __name__ == "__main__":`이 꼭 있어야 함
- I/O-bound(기다림이 대부분: 네트워크, 파일, DB): 기다리는 동안 GIL이 풀려서 스레드가 효과가 있음
    - 웹 서버 요청 처리는 대부분 I/O-bound

### 스레드 풀, 생산자-소비자 큐

- 스레드 풀(`ThreadPoolExecutor(max_workers=N)`): 일꾼 스레드 N개를 미리 만들어 두고 일을 나눠 줌
    - `submit(함수, 인자)` → Future. `future.result()`로 결과나 예외를 받음
    - `as_completed`: 끝난 순서대로, `map`: 넣은 순서대로
    - 일꾼보다 일이 많으면 나머지는 줄을 서서 기다림
        - FastAPI의 def 엔드포인트도 이런 풀(AnyIO, 기본 40개)에서 실행됨
- 생산자-소비자 큐(`queue.Queue`): 만드는 쪽은 `put`, 처리하는 쪽은 `get`
    - 큐가 스레드 사이 전달을 안전하게 해 줘서 Lock을 직접 안 써도 됨
    - `task_done()`을 처리할 때마다 불러야 `join()`이 풀림
    - 종료 신호(`None`)는 소비자 수만큼 넣음
- 백프레셔: `Queue(maxsize=3)`처럼 크기를 정하면 꽉 찼을 때 생산자가 `put`에서 기다림
    - 소비가 느리면 생산을 늦춰서 메모리가 끝없이 늘지 않게 함

### 코루틴과 asyncio

- 코루틴: `async def`로 만든, `await`에서 멈췄다가 이어서 실행되는 함수
    - 부르기만 하면 실행되지 않고 코루틴 객체만 나옴. `await`하거나 task로 올려야 실행됨
- 이벤트 루프: 스레드 하나에서 코루틴들을 돌리는 관리자
    - 한 코루틴이 `await`에서 기다리면 그동안 다른 코루틴을 실행함
    - 스레드는 OS가 강제로 바꾸고, 코루틴은 `await`에서 스스로 차례를 넘김
- 동시에 돌리기
    - `await asyncio.gather(a(), b(), c())`: 한꺼번에 돌리고 결과는 넘긴 순서대로
        - `return_exceptions=True`면 실패한 것도 예외 객체로 받아서 나머지 결과를 살림
    - `asyncio.create_task(코루틴)`: 만드는 즉시 출발. 나중에 `await task`
    - `asyncio.wait_for(코루틴, timeout=1.0)`: 시간 안에 안 끝나면 `TimeoutError`
    - `asyncio.Semaphore(N)`: `async with sem:` 안에 동시에 N개만 들어가게 제한
- 블로킹 금지
    - `async def` 안에서 `time.sleep`, `requests.get`, 동기 DB 드라이버를 쓰면 await가 없어 루프 전체가 멈춤
        - 대신 `await asyncio.sleep`, `httpx.AsyncClient`, 또는 `await run_in_threadpool(동기함수)`

### FastAPI에서 def와 async def

- `def` 엔드포인트: FastAPI가 쓰레드 풀의 작업 스레드에서 실행함. 안에서 동기 함수를 써도 됨
- `async def` 엔드포인트: 메인 스레드의 이벤트 루프에서 실행함. 안에서는 await할 수 있는 것만 씀
    - 여기서 블로킹하면 그 요청뿐 아니라 서버의 모든 async 요청이 같이 멈춤 (07 `/async-block`, 03 `/blocking`)
- 클라이언트가 순차로 보내면 어느 방식이든 10개 10초. 동시에 보내야 차이가 보임
- 외부 API를 여러 개 부를 때는 `AsyncClient` 하나를 lifespan에서 만들어 재사용하고 `gather`로 묶음

## 생각해 본 것

**1. (/thread/01_thread_basic) `join()`을 지우면 [2]의 걸린 시간은?**

0.00초로 나옴. 메인이 쓰레드 끝나기를 안 기다리고 바로 시간을 재서 그럼.
다운로드는 그 뒤에도 계속 돌아서 완료 메시지가 시간 출력보다 늦게 찍힘. 직접 지우고 돌리니 3.00초 / 0.00초.

**2. (/thread/01_thread_basic) `target=download()`처럼 괄호를 붙이면?**

download()가 메인 쓰레드에서 먼저 실행되고, 그 반환값 None이 target으로 들어감.
그래서 다운로드가 순서대로 1초씩 걸리고, 새 쓰레드는 할 일 없이 바로 끝남 (직접 해 보진 않음).

**3. (/thread/01_thread_basic) 완료 메시지 순서가 매번 같을까?**

안 같음. 세 쓰레드가 같은 1초를 기다려서 누가 먼저 깨어날지는 OS가 정함. 3번 돌리니 A B C, A B C, C B A로 바뀜.

**4. (/thread/02_args_result_daemon) 모든 쓰레드가 `results["total"]` 같은 칸에 더한다면?**

읽고 더하고 쓰는 사이에 다른 쓰레드가 끼어들어서 앞 값이 덮어써짐.
직접 해 보니 1+4+9+16+25 = 55가 나와야 하는데 16만 남음. 같은 칸에 쓰려면 Lock으로 감싸야 함 (03에서 함).

**5. (/thread/02_args_result_daemon) 데몬 쓰레드는 어디에 쓰고 어디에 쓰면 안 될까?**

heartbeat, 모니터링, 캐시 정리처럼 중간에 끊겨도 괜찮은 뒷일에 씀.
파일 저장이나 DB 쓰기처럼 끝까지 해야 하는 일엔 안 씀. 메인이 끝나면 데몬은 기다림 없이 바로 죽어서 파일이 반만 써질 수 있음.

**6. (/thread/03_race_condition_lock) `time.sleep(0.01)`을 지우면 안전한 코드일까?**

지우고 돌리니 1명 성공, 잔액 0원으로 맞게 나옴. 확인과 출금 사이가 짧아서 끼어들 틈이 거의 없어서 그럼.
그래도 안전한 건 아님. 틈이 작아진 것뿐이라 쓰레드가 많거나 운이 나쁘면 다시 틀림. 그래서 Lock이 필요.

**7. (/thread/03_race_condition_lock) Lock을 빼도 4,000,000이 나오는데 Lock이 필요한 이유는?**

빼고 3번 돌려도 4,000,000이 나옴. 지금 Python(3.14, GIL 켜짐)에서 우연히 안 겹친 것.
`counter += 1`은 읽기, 더하기, 쓰기 세 단계라 버전이나 환경(GIL 없는 Python 등)에 따라 값이 빠질 수 있음. 결과가 운에 달리면 안 되니까 Lock으로 막음.

**8. (/thread/03_race_condition_lock) Lock을 for 전체 바깥에 걸면?**

결과는 똑같이 4,000,000. 대신 한 쓰레드가 100만 번을 다 끝낼 때까지 나머지는 기다려서 사실상 순서대로 실행됨.
Lock을 400만 번 잡았다 놓는 비용이 없어져서 오히려 빨라짐. 직접 돌리니 0.43초에서 0.18초로 줆. 다만 그동안 다른 쓰레드가 아무것도 못 해서 쓰레드를 쓰는 의미가 없어짐.

**9. (/thread/04_gil_cpu_vs_io) DB 응답 기다리기는 I/O일까 CPU일까?**

I/O. 기다리는 동안 GIL이 풀려서 다른 쓰레드가 돎.
그래서 FastAPI가 def 함수를 쓰레드 풀에서 돌리면 한 요청이 DB를 기다리는 동안 다른 요청을 처리할 수 있음.

**10. (/thread/04_gil_cpu_vs_io) `if __name__ == "__main__":`을 지우면?**

Windows는 새 프로세스가 이 파일을 처음부터 다시 import함.
블록이 없으면 자식도 measure를 실행해 또 프로세스를 만들려 해서 Python이 RuntimeError로 막음 (직접 해 보진 않음).

**11. (/thread/05_threadpool_executor) max_workers를 10으로, 1000으로 바꾸면?**

10이면 작업 10개가 한 번에 돌아서 0.50초. 1000으로 해도 0.50초로 더 안 빨라짐.
작업이 10개뿐이라 일꾼이 10명 넘으면 놀고, 쓰레드마다 메모리와 전환 비용만 늘어남.

**12. (/thread/05_threadpool_executor) as_completed와 map은 언제 쓰나?**

as_completed: 끝난 것부터 바로 처리하고 싶을 때. 진행 표시나 먼저 온 응답부터 보여 주기.
map: 입력 순서대로 결과가 필요할 때. 결과를 원래 목록과 짝지어 저장할 때 편함.

**13. (/thread/05_threadpool_executor) def 엔드포인트 쓰레드 풀이 40개인데 동시 요청이 100개면?**

40개만 바로 돌고 나머지 60개는 자리가 날 때까지 줄 서서 기다림. 요청이 버려지진 않고 응답이 늦어짐.
오래 걸리는 def 함수가 많으면 이 대기가 길어져서 async def나 풀 크기 조절을 생각해야 함. async/03에서 /sync 동시 50개가 2.06초로 확인됨.

**14. (/thread/06_queue_producer_consumer) `task_done()`을 빠뜨리면?**

`orders.join()`은 넣은 개수만큼 task_done()이 와야 풀림. 빠뜨리면 주문은 다 요리해도 join이 영원히 기다림. 직접 지우고 돌리니 5초 timeout까지 안 끝남.

**15. (/thread/06_queue_producer_consumer) 종료 신호(None)를 요리사 수보다 적게 넣으면?**

None을 받은 요리사만 break하고, 못 받은 요리사는 `orders.get()`에서 계속 기다림. 그래서 그 요리사의 join()이 안 끝남.
None을 2개만 넣고 돌리니 5초 timeout까지 안 끝남.

**16. (/thread/06_queue_producer_consumer) ThreadPoolExecutor와 공통점은?**

둘 다 일을 queue에 넣고 미리 만든 일꾼 쓰레드가 꺼내 가서 처리함. submit()이 put()이고 풀 안의 쓰레드가 요리사.
차이는 Executor가 결과를 Future로 돌려주고 종료 신호와 join을 with 블록이 알아서 해 준다는 것.

**17. (/thread/07_fastapi_threadpool) 동시 요청 5개로 세 엔드포인트를 비교하면?**

`/sync` 1.18초, AnyIO worker thread 5개가 하나씩 맡음.
`/async-block` 5.02초, 전부 MainThread. time.sleep이 이벤트 루프를 막아서 하나씩 처리됨.
`/async-ok` 1.02초, 전부 MainThread 1개인데도 동시에 끝남. await 동안 루프가 다른 요청을 받음.

**18. (/thread/07_fastapi_threadpool) /async-block이 5초 걸리는 동안 /async-ok에 접속하면?**

async-block 5개를 보내 두고 0.3초 뒤 /async-ok를 부르니 5.80초 걸림. 원래 1초짜리인데 막힌 루프가 풀릴 때까지 기다림.
한 엔드포인트가 루프를 막으면 async로 잘 짠 다른 엔드포인트까지 같이 멈춤.

**19. (/thread/07_fastapi_threadpool) get_db를 쓰는 create_user를 async def로 바꾸면?**

SQLAlchemy 세션의 commit, query는 동기 함수라 async def 안에서 부르면 /async-block처럼 루프를 막음.
그동안 다른 요청을 전혀 못 받음. def로 두면 FastAPI가 쓰레드 풀에서 돌려서 괜찮음 (직접 해 보진 않음).

**20. (/thread/07_fastapi_threadpool) /sync 쓰레드 이름이 모두 'AnyIO worker thread'인 이유는?**

FastAPI는 def 엔드포인트를 AnyIO 쓰레드 풀에서 실행하고, AnyIO가 풀 쓰레드에 이 이름을 붙임.
05에서 `thread_name_prefix`로 이름 앞부분을 정한 것과 같은 원리. 이름이 같아서 ID 끝자리로 구분함.

**21. (/thread/08_practice_order_system) Lock을 쓸 때와 안 쓸 때 결과는?**

`random.seed(42)` 기준으로 Lock 사용은 성공 15, 품절 5, 남은 재고 0, 2.63초.
Lock 없음은 성공 19, 품절 1, 남은 재고 -4, 0.82초. 여러 쓰레드가 재고 확인을 동시에 통과한 뒤 sleep 동안 기다렸다가 차감해서 음수가 됨.

**22. (/thread/08_practice_order_system) 정확하면서 더 빠르게 하려면 Lock 안에 무엇을 넣고 뺄까?**

Lock 안에서는 재고 확인과 차감(예약)만 하고, 오래 걸리는 결제 확인 sleep은 Lock 밖으로 뺌.
성공 15, 품절 5, 남은 재고 0으로 정확하고 0.65초. Lock 사용보다 4배 빠름.
실제 서비스라면 결제가 실패했을 때 예약한 재고를 다시 +1 해 줘야 함.

**23. (/thread/09_backpressure) 백프레셔가 뭐고 어디서 보이나?**

소비가 느리면 큐가 꽉 차서 생산자가 put()에서 멈추게 되는 것. 뒤가 밀리면 앞을 눌러서 속도를 맞춤.
돌려 보니 생산 1~4는 0.0초에 들어가고(소비자가 1을 이미 꺼내 가서 자리가 하나 남), 생산 5는 0.5초, 생산 6은 1.0초. 소비 하나 끝날 때마다 하나씩만 들어감.

**24. (/thread/09_backpressure) maxsize를 안 주면?**

큐 크기 제한이 없어서 생산자가 6개를 0.0초에 다 넣고 끝남. 큐 크기 6까지 쌓임.
지금은 6개라 괜찮지만 생산이 끝없이 빠르면 메모리가 계속 늘어남. 그래서 maxsize로 상한을 둠.

**25. (/thread/09_backpressure) 06과 다른 점은?**

06은 `queue.Queue()`로 크기 제한이 없고 task_done/join으로 끝을 기다림.
09는 maxsize=3으로 생산 속도를 막고, 소비자 하나라 None 하나만 넣어서 끝냄. `while (item := buf.get()) is not None` 한 줄로 꺼내기와 종료 확인을 같이 함.

**26. (/thread/10_corutine) 06(쓰레드)과 뭐가 다른가?**

06은 쓰레드 3개가 OS 전환으로 번갈아 돎. 10은 쓰레드 하나 안에서 코루틴 3개가 await 지점마다 스스로 양보함.
`queue.Queue` → `asyncio.Queue`, `threading.Thread` → `asyncio.create_task`, `time.sleep` → `await asyncio.sleep`으로 바뀜. 구조(생산자, 큐, 일꾼, task_done, join)는 똑같음.

**27. (/thread/10_corutine) 왜 0.6초인가? 워커를 1개로 줄이면?**

메일 6통 × 0.3초를 워커 3개가 나눠서 2바퀴 → 0.6초. 돌리니 0.62초.
워커 1개로 바꾸니 1.84초. 기다리는 동안 양보해서 겹쳐 돌았던 거라 워커 수만큼 빨라짐.

**28. (/thread/10_corutine) `await asyncio.sleep(0.3)` 대신 `time.sleep(0.3)`을 쓰면?**

1.80초로 워커 1개와 같아짐. time.sleep은 양보 없이 쓰레드 자체를 멈춰서 다른 코루틴도 다 같이 멈춤.
async def 안에서 동기 I/O(requests, 동기 DB 드라이버)를 쓰면 안 되는 이유가 이것. FastAPI에서도 이벤트 루프 전체가 멈춤.

**29. (/thread/10_corutine) `w.cancel()`을 안 하면?**

워커가 while True라 `q.get()`에서 계속 기다림. 그래서 gather가 안 끝나서 프로그램이 안 끝남. 직접 빼고 돌리니 5초 timeout (exit 124).
06은 None을 넣어 끝냈고, 10은 cancel()로 끝냄. `gather(..., return_exceptions=True)`는 취소될 때 나는 CancelledError를 결과로 받아 줌.

**30. (/thread/10_corutine) maxsize=5는 여기서 효과가 있나?**

maxsize를 2로 줄이고 put마다 찍어 보니 메일1~5는 바로 들어가고 메일6만 0.3초 뒤에 들어감 (워커 3개가 먼저 하나씩 꺼내 가서 자리가 남).
6통짜리라 5로는 거의 안 막힘. 09처럼 생산이 훨씬 많을 때 생산자를 `await q.put()`에서 기다리게 하는 백프레셔 역할.

**31. (/async/01_coroutine_basics) 교재 예제는 왜 3초가 아니라 2초일까?**

func1(2초)과 func2(1초)가 `await asyncio.sleep`에서 동시에 기다려서 긴 쪽인 2초만 걸림 (2.01초).
같은 원리로 아침 준비도 순차 6.02초, gather 3.01초, create_task 3.01초.

**32. (/async/01_coroutine_basics) gather의 결과 리스트 순서는 끝난 순서와 같을까?**

다름. 끝난 순서는 계란 → 토스트 → 물인데 결과는 `['물 끓이기 완료', '토스트 굽기 완료', '계란 삶기 완료']`로 넘긴 순서 그대로.

**33. (/async/01_coroutine_basics) [5]는 gather로 묶었는데 왜 6초나 걸릴까?**

time.sleep은 await가 없어서 이벤트 루프에 차례를 넘기지 못함. 하나가 3초 동안 루프를 붙잡고 있어서 3+2+1 = 6초(6.00초)로 하나씩 실행됨.

**34. (/async/01_coroutine_basics) async 함수를 await 없이 호출하면 왜 '시작'이 출력되지 않을까?**

async 함수를 부르면 본문을 실행하지 않고 코루틴 객체만 만들어 돌려줌. type이 coroutine으로 나옴.
await하거나 task로 루프에 올려야 본문이 실행됨. 실행 안 한 코루틴은 close() 안 하면 never awaited 경고가 남.

**35. (/async/02_fastapi_async) 순차와 gather의 elapsed는?**

`/mypage/1/sequential` 3.02초, `/mypage/1` 1.01초. 조회 3개가 1초씩이라 순차는 더하고 gather는 가장 긴 것 하나만큼.

**36. (/async/02_fastapi_async) /mypage/99는 두 방식 중 어느 쪽이 더 빨리 404를 줄까?**

둘 다 1.0초로 같았음. 순차는 get_user에서 None이 나오자마자 404라 1초에서 멈추고, gather는 세 조회를 동시에 1초 동안 다 돌린 뒤에 user를 확인해서 1초.
시간은 같지만 gather는 필요 없는 주문, 포인트 조회까지 한 것. 실제 DB면 그만큼 부하가 더 감.

**37. (/async/02_fastapi_async) 앞 결과가 필요한 조회(회원 → 팀 → 공지)도 gather로 할 수 있을까?**

안 됨. 팀을 알아야 공지를 찾을 수 있어서 차례대로 await 해야 함.
gather는 서로 기다릴 필요 없는 조회끼리만 묶을 수 있음. 팀을 알아낸 뒤 팀 공지와 팀 멤버 목록은 gather로 같이 가능.

**38. (/async/03_sync_vs_async) bench.py 결과는?**

| 엔드포인트 | thread | 순차 10개 | 동시 10개 | 동시 50개 |
|---|---|---|---|---|
| /sync | AnyIO worker thread | 10.05초 | 1.06초 | 2.06초 |
| /async | MainThread | 10.13초 | 1.02초 | 1.09초 |
| /blocking | MainThread | 10.05초 | 10.03초 | 50.38초 |
| /fixed | MainThread | 10.04초 | 1.02초 | 2.09초 |

**39. (/async/03_sync_vs_async) 교재는 "비동기 1초, 동기 10초"라 했는데 /sync를 동시에 10개 보내면?**

1.06초. /async(1.02초)와 거의 같음. def도 쓰레드 풀에서 10개가 동시에 돌기 때문.
교재 비교에서 실제로 달랐던 것은 엔드포인트가 아니라 클라이언트가 순차로 보냈는지 동시에 보냈는지. 순차 10개는 넷 다 10초.

**40. (/async/03_sync_vs_async) /sync를 동시에 50개 보내면 왜 약 2초일까?**

쓰레드 풀이 40개라 40개가 먼저 1초 돌고, 남은 10개가 자리가 나면 다시 1초. 그래서 2.06초.
/fixed도 run_in_threadpool로 같은 풀을 써서 2.09초. /async는 쓰레드를 안 써서 50개도 1.09초.

**41. (/async/03_sync_vs_async) /blocking이 실행되는 동안 다른 사람의 /async 요청은?**

같이 멈춤. time.sleep이 메인 쓰레드의 이벤트 루프를 붙잡아서 /async도 루프가 풀릴 때까지 대기함.
/blocking 동시 50개가 50.38초로 하나씩 처리됨. 채점 테스트 `test_blocking_slows_down_other_endpoints`도 이걸 확인함.

**42. (/async/03_sync_vs_async, /async/04_external_api) async def 안에서 requests.get()을 쓰면?**

requests는 동기 라이브러리라 응답을 기다리는 동안 /blocking처럼 루프 전체가 멈춤 (직접 해 보진 않음).
async def에서는 httpx.AsyncClient처럼 await할 수 있는 라이브러리를 쓰거나, def로 바꿔 쓰레드 풀에서 돌려야 함.

**43. (/async/04_external_api) services 서버를 끄고 /orders/1과 /orders/1/safe를 보내면?**

`/orders/1`은 504 Upstream timeout, `/safe`는 200에 user, product, shipping 모두 None, errors는 셋 다 timeout.
connection error일 줄 알았는데 timeout으로 나옴. Windows는 닫힌 localhost 포트에 접속할 때 거절 응답이 오기까지 1초보다 오래 걸려서 wait_for가 먼저 끊은 것으로 보임.
services를 켜면 순차 1.54초, 동시 0.52초, `/orders/500`은 502.

**44. (/async/04_external_api) /orders/999는 왜 3초가 아니라 약 1초 만에 504가 올까?**

1.03초. gather로 세 호출이 동시에 출발하고, 배송 호출 하나가 SERVICE_TIMEOUT 1초에 걸려 예외가 나자 gather가 바로 그 예외를 올림.
`/orders/999/safe`는 나머지 둘은 받고 shipping만 timeout으로 1.01초.

**45. (/async/04_external_api) 요청마다 httpx.AsyncClient()를 새로 만들면 무엇이 손해일까?**

연결 풀을 매번 새로 만들고 버려서 TCP 연결(HTTPS면 TLS 협상까지)을 요청마다 다시 맺음. 느려지고 소켓도 많이 씀 (직접 재 보진 않음).
lifespan에서 하나 만들어 두면 같은 서버로 가는 연결을 재사용함.

**46. (/async/05_practice_health_check) URL 6개(각 0.3초)를 concurrency 2로 점검하면 몇 초? 6이면?**

concurrency 2는 0.94초. 2개씩 3번이라 0.3 × 3 = 0.9초. 6이면 한 번에 다 들어가서 0.34초.
확인용 Body(4개, timeout 1.0)는 1.33초에 up 1, down 1, timeout 2. 9999 nowhere도 43번과 같은 이유로 error가 아니라 timeout.

**47. (/async/05_practice_health_check) Semaphore를 전역 변수로 1개만 만들면?**

두 요청이 빈자리를 같이 나눠 써서, 한 사람이 concurrency 2를 보내도 다른 사람 작업 때문에 더 늦어짐.
요청마다 정한 concurrency가 지켜지지 않아서 check_all에서 요청마다 새로 만듦 (직접 해 보진 않음).

**48. (/async/05_practice_health_check) 1000개 URL을 제한 없이 동시에 점검하면?**

상대 서버는 한꺼번에 1000개 요청을 받아 공격처럼 보이거나 느려지고 차단할 수 있음.
우리 서버는 소켓과 메모리를 한꺼번에 많이 쓰고, httpx 연결 풀 한도(기본 100)에서 줄을 서서 timeout이 엉뚱하게 날 수 있음.
스키마에서 urls를 최대 50개, concurrency를 최대 20으로 막아 둔 이유.

## 실행 방법

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# thread
cd labs_y1oo5b\thread
pip install -r requirements.txt
python 08_practice_order_system.py              # 01~06, 08~10 모두 같은 방법

cd labs_y1oo5b\thread\07_fastapi_threadpool
uvicorn main:app                                # 터미널 1
python client.py                                # 터미널 2

# async
cd labs_y1oo5b\async
pip install -r requirements.txt
cd 02_fastapi_async
pytest -v                                       # 각 폴더 채점 (서버 안 띄워도 됨)
uvicorn main:app --reload

cd ..\04_external_api                           # 04, 05는 외부 서비스 서버가 하나 더 필요
uvicorn services:app --port 8001                # 터미널 1
uvicorn main:app --reload                       # 터미널 2

cd ..\03_sync_vs_async
uvicorn main:app                                # 측정할 때는 --reload 없이
python bench.py
```

- `03_sync_vs_async/client_compare.py`는 `aiohttp`가 있어야 돌아감. requirements에는 없어서 따로 `pip install aiohttp`.
- 05 확인용 Body (POST /health-check, raw JSON)

```json
{
  "urls": ["http://127.0.0.1:8001/health/api?delay=0.3",
           "http://127.0.0.1:8001/health/db?delay=0.3&code=503",
           "http://127.0.0.1:8001/health/legacy?delay=5",
           "http://127.0.0.1:9999/health/nowhere"],
  "timeout": 1.0,
  "concurrency": 2
}
```

## 헷갈렸던 개념

- **스레드와 thread life cycle**
    - 한 프로세스 안에서 메모리를 같이 쓰며 따로 실행되는 작업 흐름.
    - 생성 → 실행 대기 → 실행 → 대기(블록) → 종료로 상태가 바뀜.
        - CPU를 내준다: 스레드가 멈추고 스케줄러가 다른 스레드에 CPU 차례를 넘기는 것.
- **GIL(Global Interpreter Lock)**
    - CPython에서 한 번에 한 스레드만 Python 코드를 실행하게 막는 잠금 1개. 참조 카운트를 안전하게 지키려고 둠.
        - I/O 대기 중엔 풀려서 스레드가 I/O 작업엔 효과 있고 CPU 계산엔 없음.
        - 3.13부터 GIL 없는 빌드(free-threaded)를 실험 중.
- **코루틴(coroutine)**
    - `async def`로 만든, 중간에 멈췄다가 이어서 실행할 수 있는 함수.
        - `await`에서 스스로 멈추고 차례를 넘겨서 쓰레드 하나로 여러 일을 번갈아 처리함. 쓰레드는 OS가 강제로 바꿈.
- **yield가 스레드 설명에 나오는 까닭**
    - 실행 중인 흐름이 CPU를 스스로 양보하고 멈췄다 이어 가는 개념이라서. 코루틴의 `await`도 같은 생각.
- **시스템 프로그래밍**
    - 앱이 기대는 OS, 런타임 쪽 코드(스레드 스케줄링, 메모리, 파일, 소켓, Python 인터프리터 자체)를 C, Rust로 직접 만지는 일.
        - 앱 개발자가 "주어진 도구로 기능 만들기"라면 시스템 프로그래머는 "그 도구 자체 만들기".
