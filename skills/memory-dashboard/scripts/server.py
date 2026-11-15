#!/usr/bin/env python3
"""Local web dashboard to read, edit, and delete Claude Code auto-memory files."""

import hmac
import json
import os
import re
import secrets
import signal
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from collections.abc import Callable
from dataclasses import dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

PAGE = Path(__file__).with_name("page.html")
INDEX_NAME = "MEMORY.md"
NAME_PATTERN = re.compile(r"[A-Za-z0-9_-][A-Za-z0-9._-]*\.md")
DEFAULT_IDLE_SECONDS = 120
MAX_CHECK_SECONDS = 5
START_WAIT_SECONDS = 5
STOP_WAIT_SECONDS = 5
POLL_SECONDS = 0.1
MAX_BODY_BYTES = 1_000_000


@dataclass(frozen=True)
class Config:
    root: Path
    state: Path
    idle_seconds: float
    open_browser: bool

    @classmethod
    def from_env(cls) -> "Config":
        home = Path.home()
        return cls(
            root=Path(os.environ.get("MEMORY_DASHBOARD_ROOT", home / ".claude" / "projects")),
            state=Path(os.environ.get("MEMORY_DASHBOARD_STATE", home / ".cache" / "claude-memory-dashboard.json")),
            idle_seconds=float(os.environ.get("MEMORY_DASHBOARD_IDLE", DEFAULT_IDLE_SECONDS)),
            open_browser=os.environ.get("MEMORY_DASHBOARD_NO_OPEN") != "1",
        )


@dataclass(frozen=True)
class State:
    pid: int
    port: int
    token: str

    @property
    def url(self) -> str:
        # Reason: "localhost" may try ::1 first, where another local user could listen on this port.
        return f"http://127.0.0.1:{self.port}/?t={self.token}"


@dataclass(frozen=True)
class Reply:
    status: HTTPStatus
    body: bytes
    content_type: str = "application/json"


class RequestError(Exception):
    def __init__(self, status: HTTPStatus, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.message = message


def json_reply(payload: object, status: HTTPStatus = HTTPStatus.OK) -> Reply:
    return Reply(status, json.dumps(payload).encode())


def require_field(fields: dict[str, str], key: str) -> str:
    try:
        return fields[key]
    except KeyError as error:
        raise RequestError(HTTPStatus.BAD_REQUEST, f"missing field: {key}") from error


def read_state(path: Path) -> State | None:
    try:
        data = json.loads(path.read_text())
        return State(int(data["pid"]), int(data["port"]), str(data["token"]))
    except (OSError, ValueError, KeyError, TypeError):
        return None


def write_state(path: Path, state: State) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    descriptor = os.open(temp, os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o600)
    with os.fdopen(descriptor, "w") as file:
        json.dump({"pid": state.pid, "port": state.port, "token": state.token}, file)
    os.replace(temp, path)


def remove_state(path: Path, pid: int) -> None:
    # Reason: a newer server may have replaced the file, and its state must stay.
    state = read_state(path)
    if state is not None and state.pid == pid:
        path.unlink(missing_ok=True)


def memory_dir(root: Path, project: str) -> Path:
    folder = root / project / "memory"
    if "/" in project or project.startswith(".") or not folder.is_dir():
        raise RequestError(HTTPStatus.NOT_FOUND, "no such project")
    return folder


def memory_file(root: Path, project: str, name: str) -> Path:
    if not NAME_PATTERN.fullmatch(name):
        raise RequestError(HTTPStatus.BAD_REQUEST, "bad file name")
    folder = memory_dir(root, project)
    path = folder / name
    if path.is_symlink() or path.resolve().parent != folder.resolve():
        raise RequestError(HTTPStatus.BAD_REQUEST, "file is outside the memory folder")
    return path


def is_memory_file(path: Path) -> bool:
    return NAME_PATTERN.fullmatch(path.name) is not None and path.is_file() and not path.is_symlink()


def list_memories(root: Path) -> list[dict[str, object]]:
    projects = []
    for folder in sorted(root.glob("*/memory")):
        files = [
            {"name": path.name, "mtime_ns": str(path.stat().st_mtime_ns)}
            for path in sorted(folder.iterdir())
            if is_memory_file(path)
        ]
        if files:
            projects.append({"project": folder.parent.name, "files": files})
    return projects


def read_memory(path: Path) -> dict[str, str]:
    try:
        return {"text": path.read_bytes().decode(), "mtime_ns": str(path.stat().st_mtime_ns)}
    except FileNotFoundError as error:
        raise RequestError(HTTPStatus.NOT_FOUND, "no such file") from error


def require_unchanged(path: Path, mtime_ns: str) -> None:
    try:
        current = str(path.stat().st_mtime_ns)
    except FileNotFoundError as error:
        raise RequestError(HTTPStatus.NOT_FOUND, "no such file") from error
    if current != mtime_ns:
        raise RequestError(HTTPStatus.CONFLICT, "the file changed on disk; reload it")


def remove_index_line(folder: Path, name: str) -> None:
    index = folder / INDEX_NAME
    if not index.is_file():
        return
    link = re.compile(r"\]\(" + re.escape(name) + r"\)")
    lines = index.read_bytes().decode().splitlines(keepends=True)
    kept = [line for line in lines if not link.search(line)]
    if len(kept) != len(lines):
        index.write_bytes("".join(kept).encode())


class DashboardServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, config: Config, token: str) -> None:
        super().__init__(("127.0.0.1", 0), Handler)
        self.config = config
        self.token = token
        self.last_seen = time.monotonic()
        self.allowed_hosts = {f"localhost:{self.port}", f"127.0.0.1:{self.port}"}

    @property
    def port(self) -> int:
        return self.server_address[1]

    def stop_soon(self) -> None:
        # Reason: shutdown() blocks until serve_forever returns, so it cannot run on a request thread.
        threading.Thread(target=self.shutdown, daemon=True).start()


class Handler(BaseHTTPRequestHandler):
    server: DashboardServer

    def log_message(self, format: str, *args: object) -> None:
        # Reason: the request line holds the token, so it must never reach a log.
        return

    def do_GET(self) -> None:
        self._dispatch(self._get)

    def do_POST(self) -> None:
        self._dispatch(self._post)

    def do_PUT(self) -> None:
        self._dispatch(self._put)

    def do_DELETE(self) -> None:
        self._dispatch(self._delete)

    def _dispatch(self, action: Callable[[], Reply]) -> None:
        try:
            self._authorize()
            self.server.last_seen = time.monotonic()
            reply = action()
        except RequestError as error:
            reply = json_reply({"error": error.message}, error.status)
        except OSError as error:
            reply = json_reply({"error": error.strerror or "file error"}, HTTPStatus.INTERNAL_SERVER_ERROR)
        self.send_response(reply.status)
        self.send_header("Content-Type", reply.content_type)
        self.send_header("Content-Length", str(len(reply.body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(reply.body)

    def _authorize(self) -> None:
        url = urlsplit(self.path)
        given = parse_qs(url.query).get("t", [""])[0] if url.path == "/" else self.headers.get("X-Token", "")
        host_ok = self.headers.get("Host", "") in self.server.allowed_hosts
        if not (host_ok and hmac.compare_digest(given.encode(), self.server.token.encode())):
            raise RequestError(HTTPStatus.FORBIDDEN, "forbidden")

    def _query(self) -> dict[str, str]:
        return {key: values[0] for key, values in parse_qs(urlsplit(self.path).query).items()}

    def _body(self) -> dict[str, str]:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as error:
            raise RequestError(HTTPStatus.BAD_REQUEST, "bad Content-Length") from error
        if not 0 <= length <= MAX_BODY_BYTES:
            raise RequestError(HTTPStatus.BAD_REQUEST, "bad Content-Length")
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
        except ValueError as error:
            raise RequestError(HTTPStatus.BAD_REQUEST, "body is not JSON") from error
        if not isinstance(data, dict) or not all(isinstance(value, str) for value in data.values()):
            raise RequestError(HTTPStatus.BAD_REQUEST, "body fields must be strings")
        return data

    def _target(self, fields: dict[str, str]) -> Path:
        return memory_file(self.server.config.root, require_field(fields, "project"), require_field(fields, "name"))

    def _get(self) -> Reply:
        match urlsplit(self.path).path:
            case "/":
                return Reply(HTTPStatus.OK, PAGE.read_bytes(), "text/html; charset=utf-8")
            case "/api/ping":
                return json_reply("ok")
            case "/api/memories":
                return json_reply(list_memories(self.server.config.root))
            case "/api/file":
                return json_reply(read_memory(self._target(self._query())))
        raise RequestError(HTTPStatus.NOT_FOUND, "no such route")

    def _post(self) -> Reply:
        match urlsplit(self.path).path:
            case "/api/heartbeat":
                return json_reply("ok")
            case "/api/stop":
                self.server.stop_soon()
                return json_reply("stopping")
        raise RequestError(HTTPStatus.NOT_FOUND, "no such route")

    def _put(self) -> Reply:
        if urlsplit(self.path).path != "/api/file":
            raise RequestError(HTTPStatus.NOT_FOUND, "no such route")
        fields = self._body()
        path = self._target(fields)
        text = require_field(fields, "text")
        require_unchanged(path, require_field(fields, "mtime_ns"))
        path.write_bytes(text.encode())
        return json_reply({"mtime_ns": str(path.stat().st_mtime_ns)})

    def _delete(self) -> Reply:
        if urlsplit(self.path).path != "/api/file":
            raise RequestError(HTTPStatus.NOT_FOUND, "no such route")
        fields = self._body()
        path = self._target(fields)
        if path.name == INDEX_NAME:
            raise RequestError(HTTPStatus.BAD_REQUEST, "the index cannot be deleted")
        require_unchanged(path, require_field(fields, "mtime_ns"))
        path.unlink()
        remove_index_line(path.parent, path.name)
        return json_reply("deleted")


def watch_idle(server: DashboardServer, stopped: threading.Event) -> None:
    interval = min(MAX_CHECK_SECONDS, server.config.idle_seconds / 2)
    while not stopped.wait(interval):
        if time.monotonic() - server.last_seen > server.config.idle_seconds:
            server.shutdown()
            return


def serve(config: Config) -> None:
    with DashboardServer(config, secrets.token_urlsafe(32)) as server:
        pid = os.getpid()
        write_state(config.state, State(pid, server.port, server.token))
        stopped = threading.Event()
        threading.Thread(target=watch_idle, args=(server, stopped), daemon=True).start()
        signal.signal(signal.SIGTERM, lambda *_: server.stop_soon())
        try:
            server.serve_forever()
        finally:
            stopped.set()
            remove_state(config.state, pid)


def call(state: State, method: str, route: str) -> None:
    request = urllib.request.Request(
        f"http://127.0.0.1:{state.port}{route}", method=method, headers={"X-Token": state.token}
    )
    with urllib.request.urlopen(request, timeout=2):
        pass


def running_state(config: Config) -> State | None:
    state = read_state(config.state)
    if state is None:
        return None
    try:
        call(state, "GET", "/api/ping")
    except OSError:
        return None
    return state


def launch(config: Config) -> State:
    config.state.unlink(missing_ok=True)
    subprocess.Popen(
        [sys.executable, str(Path(__file__).resolve()), "serve"],
        start_new_session=True,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.monotonic() + START_WAIT_SECONDS
    while time.monotonic() < deadline:
        state = running_state(config)
        if state is not None:
            return state
        time.sleep(POLL_SECONDS)
    raise SystemExit("memory dashboard did not start")


def open_in_browser(url: str) -> None:
    try:
        on_wsl = "microsoft" in Path("/proc/version").read_text().lower()
    except OSError:
        on_wsl = False
    if on_wsl:
        command = ["powershell.exe", "-NoProfile", "-Command", f"Start-Process '{url}'"]
        subprocess.run(command, check=False, capture_output=True)
    else:
        webbrowser.open(url)


def start(config: Config) -> None:
    state = running_state(config) or launch(config)
    print(state.url)
    if config.open_browser:
        open_in_browser(state.url)


def is_dashboard_process(pid: int) -> bool:
    try:
        command_line = Path(f"/proc/{pid}/cmdline").read_bytes()
    except OSError:
        return False
    return Path(__file__).name.encode() in command_line and b"serve" in command_line


def stop(config: Config) -> None:
    state = read_state(config.state)
    if state is None:
        print("memory dashboard is not running")
        return
    try:
        call(state, "POST", "/api/stop")
    except OSError:
        # Risk: if the PID was reused, then a blind kill would hit an unrelated process.
        if is_dashboard_process(state.pid):
            os.kill(state.pid, signal.SIGTERM)
    deadline = time.monotonic() + STOP_WAIT_SECONDS
    while is_dashboard_process(state.pid) and time.monotonic() < deadline:
        time.sleep(POLL_SECONDS)
    config.state.unlink(missing_ok=True)
    print("memory dashboard stopped")


def main() -> None:
    commands = {"start": start, "stop": stop, "serve": serve}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        raise SystemExit("usage: server.py start | stop | serve")
    commands[sys.argv[1]](Config.from_env())


if __name__ == "__main__":
    main()
