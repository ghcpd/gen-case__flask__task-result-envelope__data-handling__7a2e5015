import time
from dataclasses import dataclass
from dataclasses import field
from datetime import datetime
from datetime import timezone
from datetime import timedelta
from typing import Any

from celery import shared_task
from celery import Task


@dataclass
class TaskResultEnvelope:
    """Wraps a task result with timing metadata for observability.

    This envelope captures when a task started, finished, how long it took,
    and the actual result payload. It is JSON-serializable through Flask's
    default JSON provider, which supports dataclasses and timedelta objects.
    """

    task_name: str
    result: Any
    started_at: datetime
    finished_at: datetime
    duration: timedelta
    status: str = "completed"

    @classmethod
    def wrap(cls, task_name: str, result: Any, started_at: datetime) -> "TaskResultEnvelope":
        finished_at = datetime.now(timezone.utc)
        return cls(
            task_name=task_name,
            result=result,
            started_at=started_at,
            finished_at=finished_at,
            duration=finished_at - started_at,
            status="completed",
        )


def _timed_task(task_name: str):
    """Decorator factory that wraps task results in a TaskResultEnvelope."""

    def decorator(func):
        def wrapper(*args, **kwargs):
            started = datetime.now(timezone.utc)
            result = func(*args, **kwargs)
            return TaskResultEnvelope.wrap(task_name, result, started)

        wrapper.__name__ = func.__name__
        wrapper.__qualname__ = func.__qualname__
        return wrapper

    return decorator


@shared_task(ignore_result=False)
def add(a: int, b: int) -> TaskResultEnvelope:
    started = datetime.now(timezone.utc)
    result = a + b
    return TaskResultEnvelope.wrap("add", result, started)


@shared_task()
def block() -> None:
    time.sleep(5)


@shared_task(bind=True, ignore_result=False)
def process(self: Task, total: int) -> object:
    started = datetime.now(timezone.utc)
    for i in range(total):
        self.update_state(state="PROGRESS", meta={"current": i + 1, "total": total})
        time.sleep(1)

    payload = {"current": total, "total": total}
    return TaskResultEnvelope.wrap("process", payload, started)
