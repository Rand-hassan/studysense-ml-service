"""StudySense LLM Gateway."""

import json
import os
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAM = os.getenv("LLM_UPSTREAM", "http://localhost:11434").rstrip("/")
PORT = int(os.getenv("GATEWAY_PORT", "8001"))

_lock = threading.Lock()
_requests = 0
_errors = 0
_total_latency = 0.0
_prompt_tokens = 0
_completion_tokens = 0
_total_tokens = 0


class Gateway(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"{self.command} {self.path}", flush=True)

    def send_json(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            return self.send_json(200, {"status": "ok"})

        if self.path == "/metrics":
            with _lock:
                metrics = (
                    "# HELP llm_requests_total Total LLM requests\n"
                    "# TYPE llm_requests_total counter\n"
                    f"llm_requests_total {_requests}\n"
                    "# HELP llm_errors_total Failed LLM requests\n"
                    "# TYPE llm_errors_total counter\n"
                    f"llm_errors_total {_errors}\n"
                    "# HELP llm_request_latency_seconds Total request latency\n"
                    "# TYPE llm_request_latency_seconds gauge\n"
                    f"llm_request_latency_seconds {_total_latency}\n"
                    "# HELP llm_prompt_tokens_total Total prompt tokens\n"
                    "# TYPE llm_prompt_tokens_total counter\n"
                    f"llm_prompt_tokens_total {_prompt_tokens}\n"
                    "# HELP llm_completion_tokens_total Total completion tokens\n"
                    "# TYPE llm_completion_tokens_total counter\n"
                    f"llm_completion_tokens_total {_completion_tokens}\n"
                    "# HELP llm_tokens_total Total tokens\n"
                    "# TYPE llm_tokens_total counter\n"
                    f"llm_tokens_total {_total_tokens}\n"
                )
            body = metrics.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            return self.wfile.write(body)

        self.proxy_request()

    def do_POST(self):
        self.proxy_request()

    def proxy_request(self):
        global _requests, _errors, _total_latency
        global _prompt_tokens, _completion_tokens, _total_tokens

        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length) if length else None

        headers = {"Content-Type": "application/json"}
        if self.headers.get("Authorization"):
            headers["Authorization"] = self.headers["Authorization"]

        request = urllib.request.Request(
            UPSTREAM + self.path,
            data=body,
            headers=headers,
            method=self.command,
        )

        start = time.perf_counter()

        try:
            with urllib.request.urlopen(request, timeout=900) as response:
                data = response.read()

                prompt = 0
                completion = 0
                total = 0

                try:
                    result = json.loads(data.decode("utf-8"))
                    usage = result.get("usage", {})
                    prompt = int(usage.get("prompt_tokens", 0))
                    completion = int(usage.get("completion_tokens", 0))
                    total = int(usage.get("total_tokens", prompt + completion))
                except (ValueError, TypeError, AttributeError):
                    pass

                self.send_response(response.status)
                self.send_header(
                    "Content-Type",
                    response.headers.get("Content-Type", "application/json"),
                )
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            with _lock:
                _requests += 1
                _total_latency += time.perf_counter() - start
                _prompt_tokens += prompt
                _completion_tokens += completion
                _total_tokens += total

        except urllib.error.HTTPError as error:
            with _lock:
                _requests += 1
                _errors += 1
            self.send_json(error.code, {"error": error.read().decode(errors="replace")})

        except (urllib.error.URLError, TimeoutError) as error:
            with _lock:
                _requests += 1
                _errors += 1
            self.send_json(502, {"error": str(error)})


if __name__ == "__main__":
    print(f"StudySense Gateway on port {PORT} -> {UPSTREAM}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Gateway).serve_forever()
