"""Serveri web. Ekzekutimi: python -m web.server"""

import json
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from demos.bracket_matching import check_brackets
from demos.task_scheduler import round_robin
from structures.queue import EmptyQueueError, Queue
from structures.stack import EmptyStackError, Stack

STATIC = Path(__file__).parent / "static"
PAGES = {
    "/": "stack.html",
    "/stack.html": "stack.html",
    "/queue.html": "queue.html",
    "/css/style.css": "css/style.css",
    "/js/api.js": "js/api.js",
    "/js/stack.js": "js/stack.js",
    "/js/queue.js": "js/queue.js",
}
TYPES = {".html": "text/html", ".css": "text/css", ".js": "text/javascript"}

structures = {"stack": Stack(), "queue": Queue()}


def use(name, op, data):
    """Thërret push/pop/peek/is_empty/clear te Stack-u ose Queue-ja."""
    structure = structures[name]
    result = None
    error = None
    try:
        if op == "push":
            value = str(data.get("value", "")).strip()
            if not value or len(value) > 10:
                raise ValueError("Vlera duhet të ketë 1 deri 10 karaktere.")
            structure.push(value)
        elif op == "pop":
            result = structure.pop()
        elif op == "peek":
            result = structure.peek()
        elif op == "is_empty":
            result = structure.is_empty()
        elif op == "clear":
            structure = structures[name] = type(structure)()
    except (EmptyStackError, EmptyQueueError) as e:
        error = e
    return {
        "ok": error is None,
        "result": result,
        "error": str(error) if error else None,
        "error_type": type(error).__name__ if error else None,
        "items": list(structure),
    }


def brackets(data):
    """Thërret check_brackets dhe i kthen hapat faqes."""
    balanced, position, message, steps = check_brackets(str(data.get("text", ""))[:120])
    return {
        "balanced": balanced,
        "position": position,
        "message": message,
        "steps": [{"index": i, "char": ch, "action": action, "stack": stack}
                  for i, ch, action, stack in steps],
    }


def scheduler(data):
    """Kontrollon detyrat, thërret round_robin dhe i kthen hapat faqes."""
    tasks = data.get("tasks")
    quantum = data.get("quantum")
    if not isinstance(tasks, list) or not 1 <= len(tasks) <= 6:
        raise ValueError("Shkruaj 1 deri 6 detyra.")
    for task in tasks:
        if not (isinstance(task, list) and len(task) == 2 and isinstance(task[1], int)):
            raise ValueError("Shkruaj detyrat si: A 5, B 3, C 1")
    if sum(burst for _, burst in tasks) > 100:
        raise ValueError("Koha totale e detyrave mund të jetë së shumti 100.")
    if not isinstance(quantum, int):
        raise ValueError("Quantum duhet të jetë numër i plotë.")

    steps, finished = round_robin(tasks, quantum)
    return {
        "quantum": quantum,
        "tasks": tasks,
        "steps": [{"start": start, "end": end, "task": name, "remaining": left,
                   "done": left == 0, "queue": queue}
                  for start, end, name, left, queue in steps],
        "finished": [{"name": name, "burst": burst, "finish": end, "waiting": waiting}
                     for name, burst, end, waiting in finished],
        "average_waiting": sum(f[3] for f in finished) / len(finished),
    }


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        """Kthen gjendjen e Stack-ut/Queue-së ose një faqe (HTML, CSS, JS)."""
        if self.path in ("/api/stack", "/api/queue"):
            self.send_json(200, use(self.path[5:], "state", {}))
            return
        name = PAGES.get(self.path)
        if name is None:
            self.send(404, "text/plain", "Nuk u gjet".encode())
            return
        file = STATIC / name
        self.send(200, TYPES[file.suffix], file.read_bytes())

    def do_POST(self):
        """Lexon kërkesën JSON dhe thërret use, brackets ose scheduler."""
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or "{}")
            parts = self.path.split("/")  # p.sh. ["", "api", "stack", "push"]
            if self.path == "/api/brackets":
                answer = brackets(data)
            elif self.path == "/api/scheduler":
                answer = scheduler(data)
            elif len(parts) == 4 and parts[2] in structures:
                answer = use(parts[2], parts[3], data)
            else:
                self.send_json(404, {"error": "Nuk u gjet"})
                return
            self.send_json(200, answer)
        except ValueError as e:
            self.send_json(400, {"error": str(e)})

    def send_json(self, status, data):
        """Kthen përgjigjen si JSON."""
        self.send(status, "application/json", json.dumps(data, ensure_ascii=False).encode())

    def send(self, status, content_type, body):
        """Dërgon statusin, llojin e përmbajtjes dhe trupin e përgjigjes."""
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        """Mos shkruaj çdo kërkesë në terminal."""


def main():
    """Ndez serverin në portin 8000 dhe hap shfletuesin."""
    server = HTTPServer(("127.0.0.1", 8000), Handler)
    print("http://localhost:8000  (Ctrl+C për ta ndalur)")
    webbrowser.open("http://localhost:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
