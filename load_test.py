import threading
import time

import requests

URL = "http://localhost:8090/metrics"
NUM_THREADS = 60
DURATION_SECONDS = 120

stop_event = threading.Event()
request_count = 0
count_lock = threading.Lock()


def worker():
    global request_count
    session = requests.Session()
    while not stop_event.is_set():
        try:
            session.get(URL, timeout=5)
        except requests.RequestException:
            pass
        with count_lock:
            request_count += 1


def main():
    threads = [threading.Thread(target=worker, daemon=True) for _ in range(NUM_THREADS)]
    for t in threads:
        t.start()

    start = time.time()
    next_report = 5
    while time.time() - start < DURATION_SECONDS:
        time.sleep(0.5)
        elapsed = time.time() - start
        if elapsed >= next_report:
            with count_lock:
                current = request_count
            print(f"[{int(elapsed)}s] requests so far: {current}")
            next_report += 5

    stop_event.set()
    for t in threads:
        t.join(timeout=2)

    print(f"Done. Total requests in {DURATION_SECONDS}s: {request_count}")


if __name__ == "__main__":
    main()
