#!/usr/bin/env python3
"""Simple Todo backend server with local JSON storage."""

from __future__ import annotations

import argparse
import json
import os
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8000
DATA_FILE = Path("tasks.json")
STATIC_FILES = {
    "/": "index.html",
    "/index.html": "index.html",
    "/styles.css": "styles.css",
    "/script.js": "script.js",
}
CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
}


class TaskStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.lock = threading.Lock()
        self._ensure_file()

    def _ensure_file(self) -> None:
        if self.path.exists():
            return
        self.path.write_text("[]", encoding="utf-8")

    def _read_tasks(self) -> list[dict]:
        raw = self.path.read_text(encoding="utf-8").strip() or "[]"
        data = json.loads(raw)
        if not isinstance(data, list):
            return []
        return data

    def _write_tasks(self, tasks: list[dict]) -> None:
        self.path.write_text(
            json.dumps(tasks, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def list(self) -> list[dict]:
        with self.lock:
            return self._read_tasks()

    def create(self, task: dict) -> dict:
        with self.lock:
            tasks = self._read_tasks()
            tasks.insert(0, task)
            self._write_tasks(tasks)
        return task

    def update_status(self, task_id: str, status: str) -> dict | None:
        with self.lock:
            tasks = self._read_tasks()
            for task in tasks:
                if task.get("id") == task_id:
                    task["status"] = status
                    self._write_tasks(tasks)
                    return task
        return None

    def delete(self, task_id: str) -> bool:
        with self.lock:
            tasks = self._read_tasks()
            filtered = [task for task in tasks if task.get("id") != task_id]
            if len(filtered) == len(tasks):
                return False
            self._write_tasks(filtered)
            return True


store = TaskStore(DATA_FILE)


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, payload: dict | list) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", CONTENT_TYPES[".json"])
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, file_path: str) -> None:
        path = Path(file_path)
        if not path.exists():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return
        body = path.read_bytes()
        content_type = CONTENT_TYPES.get(path.suffix, "application/octet-stream")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _parse_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length) if length > 0 else b"{}"
        if not body:
            return {}
        return json.loads(body.decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/tasks":
            return self._send_json(HTTPStatus.OK, store.list())
        if parsed.path in STATIC_FILES:
            return self._send_file(STATIC_FILES[parsed.path])
        self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/api/tasks":
            return self.send_error(HTTPStatus.NOT_FOUND, "Not found")

        try:
            payload = self._parse_json_body()
        except json.JSONDecodeError:
            return self._send_json(HTTPStatus.BAD_REQUEST, {"error": "JSON 格式错误"})

        title = str(payload.get("title", "")).strip()
        priority = int(payload.get("priority", 3))
        task_type = str(payload.get("type", "short"))
        status = str(payload.get("status", "todo"))
        task_id = str(payload.get("id", "")).strip()
        created_at = int(payload.get("createdAt", 0))

        if not title or not task_id or priority not in (1, 2, 3, 4, 5) or status not in (
            "todo",
            "doing",
            "done",
        ) or task_type not in ("short", "long"):
            return self._send_json(HTTPStatus.BAD_REQUEST, {"error": "任务字段不合法"})

        task = {
            "id": task_id,
            "title": title,
            "priority": priority,
            "type": task_type,
            "status": status,
            "createdAt": created_at,
        }
        store.create(task)
        return self._send_json(HTTPStatus.CREATED, task)

    def do_PUT(self) -> None:
        parsed = urlparse(self.path)
        parts = parsed.path.strip("/").split("/")
        if len(parts) != 3 or parts[0] != "api" or parts[1] != "tasks":
            return self.send_error(HTTPStatus.NOT_FOUND, "Not found")

        task_id = parts[2]
        try:
            payload = self._parse_json_body()
        except json.JSONDecodeError:
            return self._send_json(HTTPStatus.BAD_REQUEST, {"error": "JSON 格式错误"})

        status = str(payload.get("status", ""))
        if status not in ("todo", "doing", "done"):
            return self._send_json(HTTPStatus.BAD_REQUEST, {"error": "状态不合法"})

        updated = store.update_status(task_id, status)
        if updated is None:
            return self._send_json(HTTPStatus.NOT_FOUND, {"error": "任务不存在"})
        return self._send_json(HTTPStatus.OK, updated)

    def do_DELETE(self) -> None:
        parsed = urlparse(self.path)
        parts = parsed.path.strip("/").split("/")
        if len(parts) != 3 or parts[0] != "api" or parts[1] != "tasks":
            return self.send_error(HTTPStatus.NOT_FOUND, "Not found")

        deleted = store.delete(parts[2])
        if not deleted:
            return self._send_json(HTTPStatus.NOT_FOUND, {"error": "任务不存在"})
        return self._send_json(HTTPStatus.OK, {"ok": True})

    def log_message(self, format: str, *args) -> None:
        print(format % args)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Todo backend server")
    parser.add_argument(
        "--host",
        default=os.environ.get("HOST", DEFAULT_HOST),
        help="监听地址（默认 127.0.0.1，可改为 0.0.0.0 供局域网访问）",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("PORT", str(DEFAULT_PORT))),
        help="监听端口（默认 8000）",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Todo backend is running on http://{args.host}:{args.port}")
    server.serve_forever()
