"""API-ja e Queue-së për ndërfaqen web.

Përgjegjëse: Blenda Abazi

Faqja web nuk e implementon Queue-në vetë në JavaScript: çdo buton dërgon
një kërkesë këtu, dhe këtu thirret klasa jonë Python `Queue`. Kështu ajo
që shihet në ekran është sjellja e kodit tonë të vërtetë.

Çdo përgjigje e operacioneve ka formën:
    {"ok": True/False, "result": ..., "error": "...", "error_type": "...",
     "items": [...nga head te tail...], "size": n, "is_empty": True/False}
"""

import threading

from demos.task_scheduler import round_robin
from structures.queue import Queue, EmptyQueueError

MAX_VALUE_LENGTH = 10
MAX_TASKS = 6
MAX_TASK_NAME = 6
MAX_BURST = 20
MAX_QUANTUM = 10

_queue = Queue()
_lock = threading.Lock()  # serveri u shërben kërkesave paralelisht


def _response(ok=True, result=None, error=None, error_type=None):
    return 200, {
        "ok": ok,
        "result": result,
        "error": error,
        "error_type": error_type,
        "items": list(_queue),   # __iter__: nga head te tail
        "size": len(_queue),
        "is_empty": _queue.is_empty(),
    }


def get_state(body):
    with _lock:
        return _response()


def push(body):
    value = body.get("value")
    if not isinstance(value, str) or not value.strip():
        return 400, {"error": "Shkruaj një vlerë për push."}
    value = value.strip()
    if len(value) > MAX_VALUE_LENGTH:
        return 400, {"error": f"Vlera mund të ketë së shumti {MAX_VALUE_LENGTH} karaktere."}
    with _lock:
        _queue.push(value)
        return _response(result=None)  # push në Python kthen None


def pop(body):
    with _lock:
        try:
            return _response(result=_queue.pop())
        except EmptyQueueError as e:
            return _response(ok=False, error=str(e), error_type="EmptyQueueError")


def peek(body):
    with _lock:
        try:
            return _response(result=_queue.peek())
        except EmptyQueueError as e:
            return _response(ok=False, error=str(e), error_type="EmptyQueueError")


def is_empty(body):
    with _lock:
        return _response(result=_queue.is_empty())


def clear(body):
    global _queue
    with _lock:
        _queue = Queue()
        return _response()


def _is_int(value):
    # bool është nënklasë e int në Python, por True/False nuk janë kohë
    return isinstance(value, int) and not isinstance(value, bool)


def _validate_tasks(tasks):
    """Kthen listën [(emri, koha), ...] ose një mesazh gabimi (str)."""
    if not isinstance(tasks, list) or not tasks:
        return "Shkruaj të paktën një detyrë."
    if len(tasks) > MAX_TASKS:
        return f"Mund të ketë së shumti {MAX_TASKS} detyra."
    result = []
    for item in tasks:
        if not isinstance(item, list) or len(item) != 2:
            return "Çdo detyrë duhet të jetë [emri, koha]."
        name, burst = item
        if not isinstance(name, str) or not name.strip() or len(name.strip()) > MAX_TASK_NAME:
            return f"Emri i detyrës duhet të ketë 1 deri {MAX_TASK_NAME} karaktere."
        if not _is_int(burst) or not 1 <= burst <= MAX_BURST:
            return f"Koha e detyrës '{name.strip()}' duhet të jetë numër i plotë 1 deri {MAX_BURST}."
        result.append((name.strip(), burst))
    names = [name for name, _ in result]
    if len(set(names)) != len(names):
        return "Emrat e detyrave duhet të jenë të ndryshëm."
    return result


def scheduler(body):
    """Ekzekuton round_robin dhe kthen çdo hap (çdo quantum) për animacion."""
    tasks = _validate_tasks(body.get("tasks"))
    if isinstance(tasks, str):
        return 400, {"error": tasks}
    quantum = body.get("quantum")
    if not _is_int(quantum) or not 1 <= quantum <= MAX_QUANTUM:
        return 400, {"error": f"Quantum duhet të jetë numër i plotë 1 deri {MAX_QUANTUM}."}

    steps = []

    def on_step(start, end, task, queue):
        steps.append({
            "start": start,
            "end": end,
            "task": task.name,
            "remaining": task.remaining,
            "done": task.remaining == 0,
            "queue": [[t.name, t.remaining] for t in queue],  # nga head te tail
        })

    finished = round_robin(tasks, quantum, on_step=on_step)
    results = [
        {"name": t.name, "burst": t.burst, "finish": t.finish_time, "waiting": t.waiting_time}
        for t in finished
    ]
    return 200, {
        "quantum": quantum,
        "tasks": [[name, burst] for name, burst in tasks],
        "steps": steps,
        "finished": results,
        "average_waiting": sum(r["waiting"] for r in results) / len(results),
    }


ROUTES = {
    ("GET", "/api/queue"): get_state,
    ("POST", "/api/queue/push"): push,
    ("POST", "/api/queue/pop"): pop,
    ("POST", "/api/queue/peek"): peek,
    ("POST", "/api/queue/is_empty"): is_empty,
    ("POST", "/api/queue/clear"): clear,
    ("POST", "/api/scheduler"): scheduler,
}
