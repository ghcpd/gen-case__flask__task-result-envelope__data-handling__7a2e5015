from celery.result import AsyncResult
from flask import Blueprint
from flask import request

from . import tasks

bp = Blueprint("tasks", __name__, url_prefix="/tasks")


def _unwrap_result(value: object) -> dict[str, object]:
    """If the result is a TaskResultEnvelope (serialized as dict), extract
    metadata alongside the inner result for the API response."""
    if isinstance(value, dict) and "task_name" in value and "duration" in value:
        return {
            "task_name": value["task_name"],
            "result": value["result"],
            "duration_seconds": value["duration"],
            "status": value.get("status", "completed"),
        }
    return {"result": value}


@bp.get("/result/<id>")
def result(id: str) -> dict[str, object]:
    result = AsyncResult(id)
    ready = result.ready()
    raw_value = result.get() if ready else result.result
    return {
        "ready": ready,
        "successful": result.successful() if ready else None,
        "value": _unwrap_result(raw_value) if ready else raw_value,
    }


@bp.post("/add")
def add() -> dict[str, object]:
    a = request.form.get("a", type=int)
    b = request.form.get("b", type=int)
    result = tasks.add.delay(a, b)
    return {"result_id": result.id}


@bp.post("/block")
def block() -> dict[str, object]:
    result = tasks.block.delay()
    return {"result_id": result.id}


@bp.post("/process")
def process() -> dict[str, object]:
    result = tasks.process.delay(total=request.form.get("total", type=int))
    return {"result_id": result.id}
