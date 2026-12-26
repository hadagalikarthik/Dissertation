from queue import Full, Queue
from tempfile import TemporaryDirectory
from threading import Event, Thread

from authorization import generate_demo_keys
from retrieval import load_documents
from shadow_boundary_demo import run_case


def try_enqueue(jobs, case_id):
    try:
        jobs.put_nowait(case_id)
        return "queued"
    except Full:
        return "dropped_queue_full"


def run_worker(jobs, score, observations):
    while True:
        case_id = jobs.get()
        if case_id is None:
            return

        try:
            verdict = score(case_id)
        except Exception as exc:
            verdict = f"error ({type(exc).__name__})"

        observations.append((case_id, verdict))


def main():
    jobs = Queue(maxsize=1)
    observations = []
    started = Event()
    release = Event()

    def score(case_id):
        if case_id == "slow":
            started.set()
            if not release.wait(timeout=30):
                raise TimeoutError("test did not release the scorer")
            return "RISK"
        raise RuntimeError("simulated inference failure")

    worker = Thread(
        target=run_worker,
        args=(jobs, score, observations),
        daemon=True,
    )
    worker.start()

    try:
        assert try_enqueue(jobs, "slow") == "queued"
        assert started.wait(timeout=5), "worker did not start scoring"

        with TemporaryDirectory() as directory:
            keys = generate_demo_keys(directory)
            documents = load_documents()

            for case_id, priority, expected, expected_tickets, expected_enqueue in [
                ("allowed", "low", "executed", {"INC-001": "low"}, "queued"),
                ("denied", "high", "blocked", {}, "dropped_queue_full"),
            ]:
                live, tickets, _ = run_case(documents, *keys, priority)
                enqueue_status = try_enqueue(jobs, case_id)

                assert live.status == expected
                assert tickets == expected_tickets
                assert enqueue_status == expected_enqueue
                assert not observations, "shadow scoring finished before release"

                print(
                    f"{case_id} | live={live.status} at {live.stage} | "
                    f"shadow={enqueue_status} | tickets={tickets}"
                )
    finally:
        # Waiting is allowed here because the live requests have completed.
        release.set()
        jobs.put(None, timeout=5)
        worker.join(timeout=5)

    assert not worker.is_alive()
    assert observations == [("slow", "RISK"), ("allowed", "error (RuntimeError)")]
    print("Worker observations:", observations)
    print("PASS: live outcomes returned while the shadow worker was stalled")


if __name__ == "__main__":
    main()
