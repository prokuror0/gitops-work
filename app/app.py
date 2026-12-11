import json
import os
import signal
import socket
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.getenv("PORT", "8092"))
VERSION = os.getenv("APP_VERSION", "dev")
STU_VARIANT = os.getenv("STU_VARIANT", "12")
HOSTNAME = socket.gethostname()

# Это поле меняем в эксперименте «полный путь коммита»: "alerts v1" -> "alerts v2"
MESSAGE = "alerts v2"

ALERTS = [
    {"id": 1, "device": "thermo-01", "type": "temperature", "level": "warning", "value": 31.5},
    {"id": 2, "device": "gas-02", "type": "gas", "level": "critical", "value": 0.12},
]

state = {"ready": True}


def log(msg: str) -> None:
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    print(f"{ts} {msg}", flush=True)


class Handler(BaseHTTPRequestHandler):
    server_version = "alerts"

    def _send(self, code: int, payload) -> None:
        data = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/health/live":
            self._send(200, {"status": "alive"})
        elif self.path == "/health/ready":
            if state["ready"]:
                self._send(200, {"status": "ready"})
            else:
                self._send(503, {"status": "shutting down"})
        elif self.path == "/alerts":
            self._send(200, {"count": len(ALERTS), "alerts": ALERTS})
        elif self.path == "/":
            log("request GET /")
            self._send(200, {
                "service": "alerts",
                "message": MESSAGE,
                "version": VERSION,
                "pod": HOSTNAME,
                "variant": STU_VARIANT,
            })
        else:
            self._send(404, {"error": "not found"})

    def log_message(self, fmt, *args):
        pass


def make_server(port: int) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("0.0.0.0", port), Handler)


def main() -> None:
    server = make_server(PORT)

    def on_signal(signum, _frame):
        log(f"signal {signum} received, graceful shutdown started")
        state["ready"] = False
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, on_signal)
    signal.signal(signal.SIGINT, on_signal)

    log(f"alerts starting: version={VERSION} port={PORT} pod={HOSTNAME} variant={STU_VARIANT}")
    try:
        server.serve_forever()
    finally:
        server.server_close()
        log("alerts stopped cleanly")


if __name__ == "__main__":
    main()
