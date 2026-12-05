"""API-ja e Stack-ut për ndërfaqen web.

Përgjegjëse: Altina Abazi

Faqja web nuk e implementon Stack-un vetë në JavaScript: çdo buton dërgon
një kërkesë këtu, dhe këtu thirret klasa jonë Python `Stack`. Kështu ajo
që shihet në ekran është sjellja e kodit tonë të vërtetë.

Çdo përgjigje e operacioneve ka formën:
    {"ok": True/False, "result": ..., "error": "...", "error_type": "...",
     "items": [...nga maja poshtë...], "size": n, "is_empty": True/False}
"""

import threading

from demos.bracket_matching import check_brackets
from structures.stack import Stack, EmptyStackError

MAX_VALUE_LENGTH = 10
MAX_BRACKET_TEXT = 120

_stack = Stack()
_lock = threading.Lock()  # serveri u shërben kërkesave paralelisht


def _response(ok=True, result=None, error=None, error_type=None):
    return 200, {
        "ok": ok,
        "result": result,
        "error": error,
        "error_type": error_type,
        "items": list(_stack),   # __iter__: nga maja poshtë
        "size": len(_stack),
        "is_empty": _stack.is_empty(),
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
        _stack.push(value)
        return _response(result=None)  # push në Python kthen None


def pop(body):
    with _lock:
        try:
            return _response(result=_stack.pop())
        except EmptyStackError as e:
            return _response(ok=False, error=str(e), error_type="EmptyStackError")


def peek(body):
    with _lock:
        try:
            return _response(result=_stack.peek())
        except EmptyStackError as e:
            return _response(ok=False, error=str(e), error_type="EmptyStackError")


def is_empty(body):
    with _lock:
        return _response(result=_stack.is_empty())


def clear(body):
    global _stack
    with _lock:
        _stack = Stack()
        return _response()


def brackets(body):
    """Ekzekuton check_brackets dhe kthen çdo hap (push/pop) për animacion."""
    text = body.get("text", "")
    if not isinstance(text, str):
        return 400, {"error": "Teksti duhet të jetë string."}
    if len(text) > MAX_BRACKET_TEXT:
        return 400, {"error": f"Teksti mund të ketë së shumti {MAX_BRACKET_TEXT} karaktere."}

    steps = []

    def on_step(i, ch, action, stack):
        steps.append({
            "index": i,
            "char": ch,
            "action": action,
            "stack": [[c, pos] for c, pos in stack],  # nga maja poshtë
        })

    result = check_brackets(text, on_step=on_step)
    return 200, {
        "balanced": result.balanced,
        "position": result.position,
        "message": result.message,
        "steps": steps,
    }


ROUTES = {
    ("GET", "/api/stack"): get_state,
    ("POST", "/api/stack/push"): push,
    ("POST", "/api/stack/pop"): pop,
    ("POST", "/api/stack/peek"): peek,
    ("POST", "/api/stack/is_empty"): is_empty,
    ("POST", "/api/stack/clear"): clear,
    ("POST", "/api/brackets"): brackets,
}
