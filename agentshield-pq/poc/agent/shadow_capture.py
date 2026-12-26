from dataclasses import dataclass, field
from queue import Full, Queue
from typing import Callable


@dataclass
class ShadowCapture:
    case_id: str
    queue: Queue
    dropped: int = field(default=0, init=False)
    errors: int = field(default=0, init=False)

    def publish(
        self,
        model: str,
        source: str,
        live_flagged: bool,
        snapshot: Callable[[], str | dict],
    ) -> None:
        metadata = {
            "case": self.case_id,
            "model": model,
            "source": source,
            "live_flagged": live_flagged,
        }
        try:
            self.queue.put_nowait((metadata, snapshot()))
        except Full:
            self.dropped += 1
        except Exception:
            self.errors += 1
