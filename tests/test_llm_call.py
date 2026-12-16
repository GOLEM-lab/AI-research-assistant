"""Tests for code/tools/llm_call.py: the permission check, label extraction, retries, and
full runs against a mock OpenAI-compatible server on 127.0.0.1. Nothing leaves this machine."""

from __future__ import annotations

import contextlib
import gc
import io
import json
import os
import sys
import threading
import unittest
import warnings
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import helpers

llm_call = helpers.load_module("llm_call_under_test", helpers.LLM_CALL)

# In-process calls to the mock server must not go through a proxy.
os.environ["no_proxy"] = os.environ["NO_PROXY"] = "*"

# An obvious fake. It must never appear in an output file or in what the script prints.
FAKE_KEY = "test-key-not-real-0042"

README = """\
# Data inventory

| Folder or file | Source, and date obtained | AI services allowed | Can it be shared? |
|---|---|---|---|
| data/raw/corpus/ | a public corpus | any | yes |
| `data/raw/corpus/private/` | letters | none | no |
| data/raw/corpus2/ | interviews | local only | no |
| data/raw/survey/ | a survey | institutional agreement: Vibe | no |
| data/raw/empty/ | unknown |  | no |
| data/raw/placeholder/ | unknown | [any / institutional agreement: service] | no |
| data/raw/ask/ | unknown | [ask] | no |

## Approved AI servers

| Host | Service | May receive |
|---|---|---|
| gpu.example.org | a model served on the cluster | local only |
| `llm.uni.example` | the university's service | institutional agreement |
| [gpu-server.example.org] | [a model served on your institution's cluster] | [local only / institutional agreement] |
"""


def quiet(function, *args):
    """Call function, hiding what it prints; returns (result or SystemExit, printed text)."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            return function(*args), out.getvalue()
        except SystemExit as stop:
            return stop, out.getvalue()


def permitted(readme: str, dataset: str, base_url: str) -> bool:
    """True if the three checks llm_call.main() runs let the data go to base_url."""
    def checks():
        allowed, text = llm_call.allowed_level(readme, dataset)
        server = llm_call.server_level(base_url, llm_call.approved_hosts(readme))
        llm_call.check_server(allowed, text, server, base_url)
        return True
    result, _ = quiet(checks)
    return result is True


class PermissionTest(unittest.TestCase):

    def level(self, dataset, readme=README):
        result, printed = quiet(llm_call.allowed_level, readme, dataset)
        return result

    def test_values(self):
        self.assertEqual(self.level("data/raw/corpus/a.jsonl"), (3, "any"))
        self.assertEqual(self.level("data/raw/corpus2/b.jsonl"), (1, "local only"))
        self.assertEqual(self.level("data/raw/survey/w1.csv"), (2, "institutional agreement: Vibe"))
        self.assertEqual(self.level("data/raw/corpus/private/x.txt"), (0, "none"))

    def test_longest_prefix_wins(self):
        self.assertEqual(self.level("data/raw/corpus/private/")[0], 0)
        self.assertEqual(self.level("data/raw/corpus/private")[0], 0)
        self.assertEqual(self.level("data/raw/corpus/public/x.txt")[0], 3)
        # The order of the rows does not matter.
        lines = README.splitlines()
        swapped = "\n".join(lines[:4] + [lines[5], lines[4]] + lines[6:])
        self.assertLess(swapped.index("private"), swapped.index("| data/raw/corpus/ |"))
        self.assertEqual(self.level("data/raw/corpus/private/x.txt", swapped)[0], 0)
        self.assertEqual(self.level("data/raw/corpus/x.txt", swapped)[0], 3)

    def test_prefix_is_a_whole_path_component(self):
        # data/raw/corpus2/ must not be matched by the row data/raw/corpus/.
        self.assertEqual(self.level("data/raw/corpus2")[0], 1)

    def test_trailing_slash_and_backticks(self):
        self.assertEqual(self.level("data/raw/corpus")[0], 3)
        self.assertEqual(self.level("`data/raw/corpus/`")[0], 3)

    def test_no_row_is_refused(self):
        result = self.level("data/raw/other/file.txt")
        self.assertIsInstance(result, SystemExit)
        self.assertEqual(result.code, 1)

    def test_empty_and_placeholder_values_are_refused(self):
        for dataset in ("data/raw/empty/", "data/raw/placeholder/", "data/raw/ask/"):
            with self.subTest(dataset=dataset):
                self.assertIsInstance(self.level(dataset), SystemExit)

    def test_readme_without_the_column_is_refused(self):
        self.assertIsInstance(self.level("data/raw/corpus/", "# Data\n\n| a | b |\n|---|---|\n| x | y |\n"),
                              SystemExit)

    def test_approved_hosts(self):
        self.assertEqual(llm_call.approved_hosts(README), {"gpu.example.org": 1, "llm.uni.example": 2})
        self.assertEqual(llm_call.approved_hosts("# no table\n"), {})

    def test_loopback_is_local(self):
        hosts = llm_call.approved_hosts(README)
        for url in ("http://127.0.0.1:8000/v1", "http://localhost:11434/v1", "http://LOCALHOST:1234/v1",
                    "http://[::1]:8000/v1", "http://127.0.0.5/v1", "http://model.localhost/v1"):
            with self.subTest(url=url):
                self.assertEqual(llm_call.server_level(url, hosts), 1)

    def test_server_levels(self):
        hosts = llm_call.approved_hosts(README)
        self.assertEqual(llm_call.server_level("https://gpu.example.org/v1", hosts), 1)
        self.assertEqual(llm_call.server_level("https://LLM.uni.example/v1", hosts), 2)
        self.assertEqual(llm_call.server_level("https://api.example.com/v1", hosts), 3)
        self.assertEqual(llm_call.server_level("http://localhost.example.com/v1", hosts), 3)
        self.assertEqual(llm_call.server_level("http://10.0.0.5:8000/v1", hosts), 3)

    def test_decisions(self):
        cases = [
            # dataset, server, permitted?
            ("data/raw/corpus/", "https://api.example.com/v1", True),        # any -> anywhere
            ("data/raw/corpus/", "http://127.0.0.1:8000/v1", True),
            ("data/raw/corpus2/", "http://127.0.0.1:8000/v1", True),         # local only -> loopback
            ("data/raw/corpus2/", "http://localhost:11434/v1", True),
            ("data/raw/corpus2/", "https://gpu.example.org/v1", True),       # approved local-only server
            ("data/raw/corpus2/", "https://llm.uni.example/v1", False),      # institutional > local only
            ("data/raw/corpus2/", "https://api.example.com/v1", False),
            ("data/raw/survey/", "https://llm.uni.example/v1", True),        # institutional -> approved
            ("data/raw/survey/", "https://gpu.example.org/v1", True),
            ("data/raw/survey/", "http://127.0.0.1/v1", True),
            ("data/raw/survey/", "https://api.example.com/v1", False),
            ("data/raw/corpus/private/", "http://127.0.0.1:8000/v1", False),  # none -> not even local
            ("data/raw/corpus/private/", "https://api.example.com/v1", False),
            ("data/raw/unknown/", "http://127.0.0.1:8000/v1", False),        # no row
            ("data/raw/empty/", "http://127.0.0.1:8000/v1", False),          # empty value
            ("data/raw/placeholder/", "http://127.0.0.1:8000/v1", False),    # [placeholder]
        ]
        for dataset, url, expected in cases:
            with self.subTest(dataset=dataset, url=url):
                self.assertEqual(permitted(README, dataset, url), expected)

    def test_refusal_messages(self):
        result, printed = quiet(llm_call.check_server, 0, "none", 1, "http://127.0.0.1/v1")
        self.assertIsInstance(result, SystemExit)
        self.assertIn("no AI service", printed)
        result, printed = quiet(llm_call.check_server, 1, "local only", 3, "https://api.example.com/v1")
        self.assertIsInstance(result, SystemExit)
        self.assertIn("api.example.com", printed)

    def test_base_url_without_scheme_is_not_local(self):
        # Without "http://", urllib.parse finds no host name; the check must then fail
        # closed rather than count the server as this machine.
        self.assertFalse(llm_call.is_local(""))
        self.assertEqual(llm_call.server_level("api.example.com/v1", {}), 3)
        self.assertEqual(llm_call.server_level("localhost:8000/v1", {}), 3)
        self.assertFalse(permitted(README, "data/raw/corpus2/x.jsonl", "api.example.com/v1"))


class FindLabelTest(unittest.TestCase):
    LABELS = {"POSITIVE": "good", "NEGATIVE": "bad", "NEUTRAL": "neither"}

    def test_exact_answer(self):
        self.assertEqual(llm_call.find_label("POSITIVE", self.LABELS), "POSITIVE")
        self.assertEqual(llm_call.find_label("  negative \n", self.LABELS), "NEGATIVE")

    def test_trailing_full_stop(self):
        self.assertEqual(llm_call.find_label("Neutral.", self.LABELS), "NEUTRAL")

    def test_only_label_in_longer_answer(self):
        self.assertEqual(llm_call.find_label("The sentiment of this text is NEGATIVE, mostly.", self.LABELS),
                         "NEGATIVE")
        self.assertEqual(llm_call.find_label('Answer: "positive"', self.LABELS), "POSITIVE")

    def test_two_labels_give_none(self):
        self.assertIsNone(llm_call.find_label("It is either POSITIVE or NEGATIVE.", self.LABELS))

    def test_no_label_gives_none(self):
        self.assertIsNone(llm_call.find_label("I cannot decide.", self.LABELS))

    def test_substring_of_a_longer_word_is_not_a_label(self):
        labels = {"hate": "", "neutral": ""}
        self.assertIsNone(llm_call.find_label("This comment is hateful.", labels))
        self.assertIsNone(llm_call.find_label("Whatever.", {"what": ""}))
        self.assertEqual(llm_call.find_label("I would say hate, clearly.", labels), "hate")

    def test_labels_joined_by_underscore_or_hyphen(self):
        labels = {"HATE": "", "NOT_HATE": ""}
        self.assertEqual(llm_call.find_label("NOT_HATE", labels), "NOT_HATE")
        self.assertEqual(llm_call.find_label("Label: NOT_HATE", labels), "NOT_HATE")
        labels = {"hate": "", "non-hate": ""}
        self.assertEqual(llm_call.find_label("Label: non-hate", labels), "non-hate")

    def test_no_labels_or_no_text(self):
        self.assertIsNone(llm_call.find_label("POSITIVE", {}))
        self.assertIsNone(llm_call.find_label(None, self.LABELS))


class LoadTest(unittest.TestCase):

    def setUp(self):
        self.dir = helpers.make_tmpdir("llm-load-")

    def items(self, lines):
        path = self.dir / "items.jsonl"
        path.write_text("\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8")
        result, printed = quiet(llm_call.load_items, path)
        return result, printed

    def test_id_and_meta_id(self):
        result, _ = self.items([{"id": 1, "text": "a"}, {"text": "b", "meta": {"id": "x"}}])
        self.assertEqual(result, [{"id": "1", "text": "a", "options": None},
                                  {"id": "x", "text": "b", "options": None}])

    def test_duplicate_ids_refused(self):
        result, printed = self.items([{"id": 1, "text": "a"}, {"id": "1", "text": "b"}])
        self.assertIsInstance(result, SystemExit)
        self.assertIn("not unique", printed)

    def test_missing_text_or_id_refused(self):
        self.assertIsInstance(self.items([{"id": 1}])[0], SystemExit)
        self.assertIsInstance(self.items([{"text": "no id"}])[0], SystemExit)

    def test_labels_file_forms(self):
        path = self.dir / "labels.json"
        path.write_text(json.dumps({"A": {"description": "first"}, "B": {}}), encoding="utf-8")
        self.assertEqual(llm_call.load_labels(path), {"A": "first", "B": ""})
        path.write_text(json.dumps(["A", "B"]), encoding="utf-8")
        self.assertEqual(llm_call.load_labels(path), {"A": "", "B": ""})
        self.assertEqual(llm_call.load_labels(None), {})


class MockServer:
    """An OpenAI-compatible chat-completions server on 127.0.0.1, in a thread.

    `plan` decides each answer: a function (request number, body) -> (status, bytes,
    content type) or None for the default answer, which names a label from the item text."""

    def __init__(self):
        self.requests: list = []
        self.plan = None
        self.delay = 0.0
        server = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                length = int(self.headers.get("Content-Length", 0))
                raw = self.rfile.read(length)
                try:
                    body = json.loads(raw.decode("utf-8"))
                except ValueError:
                    body = None
                server.requests.append({"path": self.path, "headers": dict(self.headers), "body": body})
                if server.delay:
                    threading.Event().wait(server.delay)
                answer = server.plan(len(server.requests), body) if server.plan else None
                status, payload, kind = answer or (200, server.default(body), "application/json")
                try:
                    self.send_response(status)
                    self.send_header("Content-Type", kind)
                    self.send_header("Content-Length", str(len(payload)))
                    self.end_headers()
                    self.wfile.write(payload)
                except (BrokenPipeError, ConnectionResetError):
                    pass  # the client gave up waiting (the slow-server test)

            def log_message(self, *args):
                pass

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.httpd.server_address[1]
        self.base_url = f"http://127.0.0.1:{self.port}/v1"
        self.thread = threading.Thread(target=self.httpd.serve_forever, kwargs={"poll_interval": 0.05},
                                       daemon=True)
        self.thread.start()

    @staticmethod
    def default(body) -> bytes:
        messages = (body or {}).get("messages") or [{"content": ""}]
        text = messages[-1].get("content") or ""
        item = text.split("TEXT:", 1)[-1]
        if "lovely" in item:
            answer = "POSITIVE"
        elif "awful" in item:
            answer = "The label is negative."
        else:
            answer = "I cannot tell."
        return json.dumps({"id": "cmpl-1", "object": "chat.completion",
                           "choices": [{"index": 0, "message": {"role": "assistant", "content": answer}}],
                           "usage": {"prompt_tokens": 10, "completion_tokens": 2}}).encode("utf-8")

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()


class PostRetryTest(unittest.TestCase):
    """post() retries on 429, 500, 502, 503, 504 and on unreachable servers, up to four
    attempts in all. time.sleep is replaced so that the test does not wait."""

    def setUp(self):
        self.server = MockServer()
        self.url = self.server.base_url + "/chat/completions"
        patcher = mock.patch.object(llm_call.time, "sleep")
        self.sleep = patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.server.close)

    def fail_first(self, statuses):
        def plan(n, body):
            if n <= len(statuses):
                return statuses[n - 1], b'{"error": "busy"}', "application/json"
            return None
        self.server.plan = plan

    def test_429_then_success(self):
        self.fail_first([429])
        response = llm_call.post(self.url, FAKE_KEY, {"model": "m", "messages": [{"role": "user", "content": "x"}]})
        self.assertIn("choices", response)
        self.assertEqual(len(self.server.requests), 2)
        self.assertEqual(self.sleep.call_count, 1)

    def test_500_and_503_then_success(self):
        self.fail_first([500, 503])
        llm_call.post(self.url, "", {"model": "m", "messages": [{"role": "user", "content": "x"}]})
        self.assertEqual(len(self.server.requests), 3)

    def test_gives_up_after_four_attempts(self):
        self.fail_first([500] * 10)
        with self.assertRaisesRegex(RuntimeError, "HTTP 500"):
            llm_call.post(self.url, "", {"model": "m", "messages": []})
        self.assertEqual(len(self.server.requests), 4)

    def test_no_retry_on_400(self):
        self.fail_first([400])
        with self.assertRaisesRegex(RuntimeError, "HTTP 400"):
            llm_call.post(self.url, "", {"model": "m", "messages": []})
        self.assertEqual(len(self.server.requests), 1)
        self.sleep.assert_not_called()

    def test_unreachable_server(self):
        closed = MockServer()
        url = closed.base_url + "/chat/completions"
        closed.close()
        with self.assertRaisesRegex(RuntimeError, "cannot reach the server"):
            llm_call.post(url, "", {"model": "m", "messages": []}, timeout=5)
        self.assertEqual(self.sleep.call_count, 3)

    def test_authorization_header(self):
        llm_call.post(self.url, FAKE_KEY, {"model": "m", "messages": [{"role": "user", "content": "x"}]})
        llm_call.post(self.url, "", {"model": "m", "messages": [{"role": "user", "content": "x"}]})
        self.assertEqual(self.server.requests[0]["headers"].get("Authorization"), f"Bearer {FAKE_KEY}")
        self.assertNotIn("Authorization", self.server.requests[1]["headers"])

    def test_slow_server_is_an_error_not_a_crash(self):
        # A read timeout is retried like an unreachable server, then becomes RuntimeError,
        # which main() records for the item instead of ending the run with a traceback.
        self.server.delay = 0.5
        with self.assertRaisesRegex(RuntimeError, "cannot reach the server"):
            llm_call.post(self.url, "", {"model": "m", "messages": []}, timeout=0.1)
        self.assertEqual(len(self.server.requests), 4)
        self.assertEqual(self.sleep.call_count, 3)

    def test_non_json_answer_is_not_retried(self):
        self.server.plan = lambda n, body: (200, b"<html>not an API</html>", "text/html")
        with self.assertRaisesRegex(RuntimeError, "the server's answer is not JSON"):
            llm_call.post(self.url, "", {"model": "m", "messages": []})
        self.assertEqual(len(self.server.requests), 1)
        self.sleep.assert_not_called()

    def test_retried_http_errors_are_closed(self):
        # An HTTPError left open is closed later by the garbage collector, with a
        # ResourceWarning; post() closes each one itself.
        self.fail_first([429, 503])
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ResourceWarning)
            llm_call.post(self.url, "", {"model": "m", "messages": [{"role": "user", "content": "x"}]})
            gc.collect()
        leaked = [w for w in caught if "HTTPError" in str(w.message)]
        self.assertEqual(leaked, [])


class EndToEndTest(unittest.TestCase):
    """llm_call.py as a subprocess, in a temporary project folder, against the mock server."""

    ITEMS = [
        {"id": "1", "text": "What a lovely day."},
        {"id": "2", "text": "An awful film."},
        {"id": "3", "text": "The train leaves at nine."},
        {"text": "Another lovely surprise.", "meta": {"id": "m4"}},
    ]

    def setUp(self):
        self.server = MockServer()
        self.addCleanup(self.server.close)
        self.dir = helpers.make_tmpdir("llm-run-")
        (self.dir / "data").mkdir()
        (self.dir / "data" / "README.md").write_text(README, encoding="utf-8")
        self.write_items(self.ITEMS)
        (self.dir / "prompt.txt").write_text("Labels:\n{labels}\n\nTEXT: {text}\n", encoding="utf-8")
        (self.dir / "labels.json").write_text(json.dumps({
            "POSITIVE": {"description": "a good feeling"},
            "NEGATIVE": {"description": "a bad feeling"},
        }), encoding="utf-8")
        self.write_env(self.server.base_url)

    def write_items(self, items, name="items.jsonl"):
        (self.dir / name).write_text("".join(json.dumps(i) + "\n" for i in items), encoding="utf-8")

    def write_env(self, base_url):
        (self.dir / ".env").write_text(
            f"LLM_BASE_URL={base_url}\nLLM_MODEL=mock-model\nLLM_API_KEY={FAKE_KEY}\n", encoding="utf-8")

    def cli(self, *args, dataset="data/raw/corpus/", out="results/runs/r1", items="items.jsonl",
            prompt="prompt.txt", labels="labels.json"):
        cmd = [sys.executable, helpers.LLM_CALL, "--items", items, "--prompt", prompt,
               "--dataset", dataset, "--readme", "data/README.md", "--env", ".env"]
        if labels:
            cmd += ["--labels", labels]
        if out:
            cmd += ["--out", out]
        return helpers.run(cmd + list(args), cwd=self.dir)

    def responses(self, out="results/runs/r1"):
        path = self.dir / out / "responses.jsonl"
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]

    def assert_key_nowhere(self, result, out="results/runs/r1"):
        self.assertNotIn(FAKE_KEY, result.stdout + result.stderr)
        folder = self.dir / out
        if folder.exists():
            for path in folder.rglob("*"):
                if path.is_file():
                    self.assertNotIn(FAKE_KEY, path.read_text(encoding="utf-8"), path.name)

    def test_full_run(self):
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        rows = self.responses()
        self.assertEqual(len(rows), 4)
        for row in rows:
            self.assertEqual(set(row), {"id", "run", "label", "response", "error"})
            self.assertEqual(row["run"], 1)
            self.assertIsNone(row["error"])
            self.assertIn("choices", row["response"])  # the raw response, unedited
        self.assertEqual([r["id"] for r in rows], ["1", "2", "3", "m4"])
        self.assertEqual([r["label"] for r in rows], ["POSITIVE", "NEGATIVE", None, "POSITIVE"])
        out = self.dir / "results" / "runs" / "r1"
        config = json.loads((out / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(config["model"], "mock-model")
        self.assertEqual(config["server"], "127.0.0.1")
        self.assertEqual(config["n_items"], 4)
        self.assertEqual(config["runs"], 1)
        self.assertEqual(config["ai_services_allowed"], "any")
        self.assertEqual(config["counts"], {"sent": 4, "answered": 4, "errors": 0, "no_label": 1})
        self.assertEqual(config["usage"], {"prompt_tokens": 40, "completion_tokens": 8})
        self.assertEqual(len(config["prompt_sha256"]), 64)
        readme = (out / "README.md").read_text(encoding="utf-8")
        self.assertIn("mock-model", readme)
        self.assertIn("Requests sent: 4", readme)
        self.assertIn("NOTE", result.stdout)  # one answer without a label
        self.assert_key_nowhere(result)
        # What the server received.
        self.assertEqual(len(self.server.requests), 4)
        first = self.server.requests[0]
        self.assertEqual(first["path"], "/v1/chat/completions")
        self.assertEqual(first["headers"].get("Authorization"), f"Bearer {FAKE_KEY}")
        self.assertEqual(first["body"]["model"], "mock-model")
        content = first["body"]["messages"][-1]["content"]
        self.assertIn("POSITIVE: a good feeling\nNEGATIVE: a bad feeling", content)
        self.assertIn("TEXT: What a lovely day.", content)

    def test_three_runs(self):
        result = self.cli("--runs", "3")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        rows = self.responses()
        self.assertEqual(len(rows), 12)
        self.assertEqual(sorted({r["run"] for r in rows}), [1, 2, 3])
        for run in (1, 2, 3):
            self.assertEqual(sorted(r["id"] for r in rows if r["run"] == run), ["1", "2", "3", "m4"])
        self.assertEqual(len(self.server.requests), 12)
        self.assert_key_nowhere(result)

    def test_max_items(self):
        result = self.cli("--max-items", "2")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual([r["id"] for r in self.responses()], ["1", "2"])
        self.assertEqual(len(self.server.requests), 2)

    def test_estimate_sends_nothing(self):
        result = self.cli("--estimate", "--runs", "3", out=None)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("4 items x 3 run(s) = 12 requests", result.stdout)
        self.assertIn("nothing sent", result.stdout)
        self.assertEqual(self.server.requests, [])
        self.assertFalse((self.dir / "results").exists())

    def test_dry_run_sends_nothing(self):
        result = self.cli("--dry-run", out=None)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Dry run: nothing sent", result.stdout)
        self.assertIn("What a lovely day.", result.stdout)
        self.assertIn("mock-model", result.stdout)
        self.assertEqual(self.server.requests, [])
        self.assertFalse((self.dir / "results").exists())
        self.assert_key_nowhere(result)

    def test_dry_run_still_checks_permission(self):
        result = self.cli("--dry-run", dataset="data/raw/corpus/private/", out=None)
        self.assertEqual(result.returncode, 1)
        self.assertIn("STOP", result.stdout)
        self.assertNotIn("Dry run", result.stdout)

    def test_existing_out_refused(self):
        (self.dir / "results" / "runs" / "r1").mkdir(parents=True)
        result = self.cli()
        self.assertEqual(result.returncode, 1)
        self.assertIn("exists already", result.stdout)
        self.assertEqual(self.server.requests, [])
        self.assertEqual(list((self.dir / "results" / "runs" / "r1").iterdir()), [])

    def test_out_required_for_a_run(self):
        result = self.cli(out=None)
        self.assertEqual(result.returncode, 1)
        self.assertIn("--out", result.stdout)
        self.assertEqual(self.server.requests, [])

    def test_duplicate_ids_refused(self):
        self.write_items([{"id": "1", "text": "a"}, {"meta": {"id": "1"}, "text": "b"}])
        result = self.cli()
        self.assertEqual(result.returncode, 1)
        self.assertIn("not unique", result.stdout)
        self.assertEqual(self.server.requests, [])
        self.assertFalse((self.dir / "results").exists())

    def test_prompt_without_text_refused(self):
        (self.dir / "bad.txt").write_text("Labels: {labels}\n", encoding="utf-8")
        result = self.cli(prompt="bad.txt")
        self.assertEqual(result.returncode, 1)
        self.assertIn("{text}", result.stdout)
        self.assertEqual(self.server.requests, [])

    def test_runs_below_one_refused(self):
        result = self.cli("--runs", "0")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.server.requests, [])

    def test_options_inserted(self):
        (self.dir / "judge.txt").write_text("TEXT: {text}\nOptions:\n{options}\nAnswer.", encoding="utf-8")
        self.write_items([
            {"id": "j1", "text": "A lovely mess.", "options": ["NEGATIVE", "POSITIVE"]},
            {"id": "j2", "text": "Awful but fine.", "options": ["POSITIVE", "NEGATIVE"]},
        ], name="blind.jsonl")
        result = self.cli(items="blind.jsonl", prompt="judge.txt")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        sent = [r["body"]["messages"][-1]["content"] for r in self.server.requests]
        self.assertIn("Options:\nNEGATIVE: a bad feeling\nPOSITIVE: a good feeling\nAnswer.", sent[0])
        self.assertIn("Options:\nPOSITIVE: a good feeling\nNEGATIVE: a bad feeling\nAnswer.", sent[1])

    def test_options_prompt_without_labels_file_refuses_items_without_options(self):
        (self.dir / "judge.txt").write_text("TEXT: {text}\n{options}", encoding="utf-8")
        result = self.cli(prompt="judge.txt", labels=None)
        self.assertEqual(result.returncode, 1)
        self.assertIn("4 item(s) have no 'options', e.g. 1", result.stdout)
        self.assertIn("--labels", result.stdout)
        self.assertEqual(self.server.requests, [])
        self.assertFalse((self.dir / "results").exists())

    def test_options_prompt_gives_items_without_options_every_label(self):
        (self.dir / "judge.txt").write_text("TEXT: {text}\nOptions:\n{options}\nAnswer.", encoding="utf-8")
        result = self.cli(prompt="judge.txt")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(self.server.requests), 4)
        for request in self.server.requests:
            self.assertIn("Options:\nPOSITIVE: a good feeling\nNEGATIVE: a bad feeling\nAnswer.",
                          request["body"]["messages"][-1]["content"])

    def test_blind_file_random_items_get_every_label(self):
        # 'agreement.py sample --random' writes "options": [] for the random items.
        (self.dir / "judge.txt").write_text("TEXT: {text}\nOptions:\n{options}\nAnswer.", encoding="utf-8")
        self.write_items([{"id": "j1", "text": "A lovely mess.", "options": ["NEGATIVE", "POSITIVE"]},
                          {"id": "r1", "text": "An awful wait.", "options": []}], name="blind.jsonl")
        result = self.cli(items="blind.jsonl", prompt="judge.txt")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        sent = [r["body"]["messages"][-1]["content"] for r in self.server.requests]
        self.assertEqual(len(sent), 2)
        self.assertIn("TEXT: A lovely mess.\nOptions:\nNEGATIVE: a bad feeling\nPOSITIVE: a good feeling\nAnswer.",
                      sent[0])
        self.assertIn("TEXT: An awful wait.\nOptions:\nPOSITIVE: a good feeling\nNEGATIVE: a bad feeling\nAnswer.",
                      sent[1])
        self.assertEqual([r["label"] for r in self.responses()], ["POSITIVE", "NEGATIVE"])

    def test_blind_file_random_items_refused_without_labels_file(self):
        (self.dir / "judge.txt").write_text("TEXT: {text}\n{options}", encoding="utf-8")
        self.write_items([{"id": "j1", "text": "t", "options": ["A", "B"]},
                          {"id": "r1", "text": "t", "options": []}], name="blind.jsonl")
        result = self.cli(items="blind.jsonl", prompt="judge.txt", labels=None)
        self.assertEqual(result.returncode, 1)
        self.assertIn("1 item(s) have no 'options', e.g. r1", result.stdout)
        self.assertEqual(self.server.requests, [])

    def test_system_prompt_and_settings(self):
        (self.dir / "system.txt").write_text("You annotate.", encoding="utf-8")
        result = self.cli("--system", "system.txt", "--temperature", "0", "--seed", "11", "--max-items", "1")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        body = self.server.requests[0]["body"]
        self.assertEqual(body["messages"][0], {"role": "system", "content": "You annotate."})
        self.assertEqual(body["temperature"], 0.0)
        self.assertEqual(body["seed"], 11)
        config = json.loads((self.dir / "results/runs/r1/config.json").read_text(encoding="utf-8"))
        self.assertEqual(config["settings"], {"temperature": 0.0, "seed": 11})

    def test_server_error_is_recorded_and_run_continues(self):
        self.server.plan = lambda n, body: ((400, b'{"error": "bad request"}', "application/json")
                                            if "awful" in json.dumps(body) else None)
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        rows = {r["id"]: r for r in self.responses()}
        self.assertIn("HTTP 400", rows["2"]["error"])
        self.assertIsNone(rows["2"]["label"])
        self.assertIsNone(rows["2"]["response"])
        self.assertEqual(rows["1"]["label"], "POSITIVE")
        config = json.loads((self.dir / "results/runs/r1/config.json").read_text(encoding="utf-8"))
        self.assertEqual(config["counts"]["errors"], 1)
        self.assertIn("NOTE", result.stdout)

    def test_non_json_answer_is_recorded_not_a_crash(self):
        # An HTML page from a proxy or a wrong base URL is an error for the item, not retried.
        self.server.plan = lambda n, body: (200, b"<html>not an API</html>", "text/html")
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertTrue((self.dir / "results/runs/r1/config.json").exists())
        self.assertTrue((self.dir / "results/runs/r1/README.md").exists())
        rows = self.responses()
        self.assertEqual(len(rows), 4)
        for row in rows:
            self.assertIn("the server's answer is not JSON", row["error"])
            self.assertIsNone(row["response"])
        self.assertEqual(len(self.server.requests), 4)  # one per item: no retries
        config = json.loads((self.dir / "results/runs/r1/config.json").read_text(encoding="utf-8"))
        self.assertEqual(config["counts"], {"sent": 4, "answered": 0, "errors": 4, "no_label": 0})
        self.assertIn("NOTE", result.stdout)

    def test_odd_usage_field_is_ignored(self):
        # Token counts are a convenience: a missing, non-numeric or non-object "usage" is
        # skipped, and the answer and its label are still recorded.
        usages = [{"prompt_tokens": "n/a"}, "none", None, {"prompt_tokens": 7, "completion_tokens": "x"}]
        def plan(n, body):
            answer = {"choices": [{"message": {"content": "POSITIVE"}}]}
            if usages[n - 1] is not None:
                answer["usage"] = usages[n - 1]
            return 200, json.dumps(answer).encode("utf-8"), "application/json"
        self.server.plan = plan
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        rows = self.responses()
        self.assertEqual(len(rows), 4)
        for row in rows:
            self.assertIsNone(row["error"])
            self.assertEqual(row["label"], "POSITIVE")
            self.assertIsNotNone(row["response"])
        self.assertEqual(rows[1]["response"]["usage"], "none")  # the raw response, unedited
        config = json.loads((self.dir / "results/runs/r1/config.json").read_text(encoding="utf-8"))
        self.assertEqual(config["counts"], {"sent": 4, "answered": 4, "errors": 0, "no_label": 0})
        self.assertEqual(config["usage"], {"prompt_tokens": 7, "completion_tokens": 0})

    def test_answer_outside_the_offered_options_gives_no_label(self):
        (self.dir / "judge.txt").write_text("TEXT: {text}\nOptions:\n{options}\nAnswer.", encoding="utf-8")
        self.write_items([
            {"id": "j1", "text": "A lovely mess.", "options": ["NEGATIVE", "NEUTRAL"]},   # POSITIVE not offered
            {"id": "j2", "text": "An awful wait.", "options": ["POSITIVE", "NEGATIVE"]},
            {"id": "r1", "text": "A lovely view.", "options": []},                        # every label
        ], name="blind.jsonl")
        result = self.cli(items="blind.jsonl", prompt="judge.txt")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        rows = {r["id"]: r for r in self.responses()}
        self.assertIsNone(rows["j1"]["label"])
        self.assertIsNone(rows["j1"]["error"])
        self.assertEqual(rows["j1"]["response"]["choices"][0]["message"]["content"], "POSITIVE")
        self.assertEqual(rows["j2"]["label"], "NEGATIVE")
        self.assertEqual(rows["r1"]["label"], "POSITIVE")
        sent = self.server.requests[0]["body"]["messages"][-1]["content"]
        self.assertIn("Options:\nNEGATIVE: a bad feeling\nNEUTRAL\nAnswer.", sent)  # NEUTRAL has no description
        config = json.loads((self.dir / "results/runs/r1/config.json").read_text(encoding="utf-8"))
        self.assertEqual(config["counts"], {"sent": 3, "answered": 3, "errors": 0, "no_label": 1})
        self.assertIn("NOTE", result.stdout)

    def test_options_without_labels_file(self):
        # Without --labels, items with options are still labelled, from their own options.
        (self.dir / "judge.txt").write_text("TEXT: {text}\nOptions:\n{options}\nAnswer.", encoding="utf-8")
        self.write_items([
            {"id": "j1", "text": "A lovely mess.", "options": ["NEGATIVE", "POSITIVE"]},
            {"id": "j2", "text": "An awful wait.", "options": ["NEGATIVE", "POSITIVE"]},
            {"id": "j3", "text": "A lovely view.", "options": ["NEGATIVE", "NEUTRAL"]},
            {"id": "j4", "text": "The train leaves at nine.", "options": ["POSITIVE", "NEGATIVE"]},
        ], name="blind.jsonl")
        result = self.cli(items="blind.jsonl", prompt="judge.txt", labels=None)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual([r["label"] for r in self.responses()], ["POSITIVE", "NEGATIVE", None, None])
        sent = self.server.requests[0]["body"]["messages"][-1]["content"]
        self.assertIn("Options:\nNEGATIVE\nPOSITIVE\nAnswer.", sent)
        config = json.loads((self.dir / "results/runs/r1/config.json").read_text(encoding="utf-8"))
        self.assertIsNone(config["labels"])
        self.assertEqual(config["counts"], {"sent": 4, "answered": 4, "errors": 0, "no_label": 2})

    def test_items_without_options_and_no_labels_file_get_no_label(self):
        result = self.cli(labels=None)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual([r["label"] for r in self.responses()], [None] * 4)
        config = json.loads((self.dir / "results/runs/r1/config.json").read_text(encoding="utf-8"))
        self.assertEqual(config["counts"], {"sent": 4, "answered": 4, "errors": 0, "no_label": 0})

    # Permission refusals end to end. Remote servers are tested with --dry-run, which runs
    # every check and sends nothing, so that a failing check could not reach the network.

    def test_none_refused_even_for_loopback(self):
        result = self.cli(dataset="data/raw/corpus/private/notes.txt")
        self.assertEqual(result.returncode, 1)
        self.assertIn("no AI service", result.stdout)
        self.assertEqual(self.server.requests, [])
        self.assertFalse((self.dir / "results").exists())

    def test_no_row_refused(self):
        result = self.cli(dataset="data/raw/elsewhere/")
        self.assertEqual(result.returncode, 1)
        self.assertIn("has no row", result.stdout)
        self.assertEqual(self.server.requests, [])

    def test_placeholder_refused(self):
        result = self.cli(dataset="data/raw/ask/")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.server.requests, [])

    def test_local_only_to_loopback_allowed(self):
        result = self.cli(dataset="data/raw/corpus2/")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(self.server.requests), 4)

    def test_local_only_to_remote_refused(self):
        self.write_env("https://llm.example.invalid/v1")
        result = self.cli("--dry-run", dataset="data/raw/corpus2/", out=None)
        self.assertEqual(result.returncode, 1)
        self.assertIn("llm.example.invalid", result.stdout)
        self.assertNotIn("Dry run", result.stdout)

    def test_institutional_to_approved_server_allowed(self):
        self.write_env("https://llm.uni.example/v1")
        result = self.cli("--dry-run", dataset="data/raw/survey/", out=None)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Dry run", result.stdout)

    def test_local_only_to_institutional_server_refused(self):
        self.write_env("https://llm.uni.example/v1")
        result = self.cli("--dry-run", dataset="data/raw/corpus2/", out=None)
        self.assertEqual(result.returncode, 1)

    def test_environment_overrides_env_file(self):
        # The documented order: values in .env are overridden by the environment.
        cmd = [sys.executable, helpers.LLM_CALL, "--items", "items.jsonl", "--prompt", "prompt.txt",
               "--dataset", "data/raw/corpus2/", "--readme", "data/README.md", "--env", ".env", "--dry-run"]
        result = helpers.run(cmd, cwd=self.dir, LLM_BASE_URL="https://elsewhere.example.invalid/v1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("elsewhere.example.invalid", result.stdout)

    def test_max_items_zero_is_not_all_items(self):
        for value in ("0", "-1"):
            result = self.cli("--estimate", "--max-items", value, out=None)
            self.assertEqual(result.returncode, 1, value)
            self.assertIn("--max-items must be 1 or more.", result.stdout)
            self.assertNotIn("items x", result.stdout)
        result = self.cli("--max-items", "0", out="results/runs/r0")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.server.requests, [])
        self.assertFalse((self.dir / "results").exists())

    def test_base_url_without_scheme_refused(self):
        # Without a scheme, urllib.parse finds no host name, and the permission check could
        # not tell where the data would go.
        for base_url in ("api.example.com/v1", "localhost:8000/v1", f"127.0.0.1:{self.server.port}/v1",
                         "ftp://files.example.invalid/v1"):
            self.write_env(base_url)
            for args, out in ((("--dry-run",), None), ((), "results/runs/r1")):
                result = self.cli(*args, out=out)
                self.assertEqual(result.returncode, 1, (base_url, result.stdout + result.stderr))
                self.assertIn("LLM_BASE_URL must begin with http:// or https://", result.stdout)
                self.assertNotIn("Dry run", result.stdout)
                self.assert_key_nowhere(result)
        self.assertEqual(self.server.requests, [])
        self.assertFalse((self.dir / "results").exists())


class JudgeWorkflowTest(unittest.TestCase):
    """The documented judge workflow (annotation-design, section 7), end to end: two
    annotators' labels, 'agreement.py sample' with --random, then llm_call.py with the
    template's judge prompt and --labels, against the mock server."""

    LABELS = {
        "POSITIVE": {"description": "the text expresses a good feeling", "do_not_mark": [], "examples": []},
        "NEGATIVE": {"description": "the text expresses a bad feeling", "do_not_mark": [], "examples": []},
        "NEUTRAL": {"description": "the text expresses no feeling", "do_not_mark": [], "examples": []},
    }
    # Annotator names that must never reach the judge.
    FIRST, SECOND = "annotator_quill", "annotator_ledger"
    FIRST_LABELS = ["POSITIVE", "POSITIVE", "NEGATIVE", "NEUTRAL", "POSITIVE", "NEGATIVE",
                    "NEUTRAL", "POSITIVE", "NEGATIVE", "NEUTRAL", "POSITIVE", "NEGATIVE"]
    SECOND_LABELS = ["NEGATIVE", "POSITIVE", "NEUTRAL", "NEUTRAL", "NEUTRAL", "NEGATIVE",
                     "POSITIVE", "POSITIVE", "POSITIVE", "NEUTRAL", "POSITIVE", "NEGATIVE"]
    TEXTS = ["A lovely afternoon", "An awful queue", "A plain timetable"]

    def setUp(self):
        self.server = MockServer()
        self.addCleanup(self.server.close)
        self.dir = helpers.make_tmpdir("llm-judge-")
        (self.dir / "data").mkdir()
        (self.dir / "data" / "README.md").write_text(README, encoding="utf-8")
        (self.dir / ".env").write_text(
            f"LLM_BASE_URL={self.server.base_url}\nLLM_MODEL=mock-judge\nLLM_API_KEY={FAKE_KEY}\n",
            encoding="utf-8")
        (self.dir / "labels.json").write_text(json.dumps(self.LABELS, indent=2), encoding="utf-8")
        ids = [f"u{n}" for n in range(1, 13)]
        self.texts = {i: f"{self.TEXTS[n % 3]}, item {i}." for n, i in enumerate(ids)}
        with (self.dir / "items.jsonl").open("w", encoding="utf-8") as out:
            for i in ids:
                out.write(json.dumps({"id": i, "text": self.texts[i]}) + "\n")
        for name, labels in ((self.FIRST, self.FIRST_LABELS), (self.SECOND, self.SECOND_LABELS)):
            with (self.dir / f"{name}.jsonl").open("w", encoding="utf-8") as out:
                for i, label in zip(ids, labels):
                    out.write(json.dumps({"id": i, "annotator": name, "label": label}) + "\n")
        # The template's judge prompt, with its lines in brackets replaced as a researcher would.
        template = (helpers.ROOT / ".agents" / "skills" / "annotation-design" / "templates"
                    / "judge-prompt.txt").read_text(encoding="utf-8")
        self.assertIn("{text}", template)
        self.assertIn("{options}", template)
        lines = ["Decide which label fits a short review." if line.startswith("[") else line
                 for line in template.splitlines()]
        (self.dir / "judge-prompt.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def test_judge_run_on_blind_file_with_random_items(self):
        sample = helpers.run([sys.executable, helpers.AGREEMENT, "sample",
                              f"{self.FIRST}.jsonl", f"{self.SECOND}.jsonl",
                              "--a", self.FIRST, "--b", self.SECOND, "--items", "items.jsonl",
                              "--out", "judge_blind.jsonl", "--key", "judge_key.jsonl",
                              "--disagreements", "150", "--random", "3", "--seed", "0"], cwd=self.dir)
        self.assertEqual(sample.returncode, 0, sample.stdout + sample.stderr)
        self.assertIn("12 items labelled by both; 5 disagreements", sample.stdout)
        # The judge names a label from the text alone, whatever it was offered.
        answers = {"lovely": "POSITIVE", "awful": "The label is negative.", "plain": "NEUTRAL"}
        def judge(n, body):
            content = body["messages"][-1]["content"]
            answer = next(a for word, a in answers.items() if word in content)
            return 200, json.dumps({"choices": [{"message": {"content": answer}}],
                                    "usage": {"prompt_tokens": 10, "completion_tokens": 1}}).encode("utf-8"), \
                "application/json"
        self.server.plan = judge
        blind = [json.loads(line) for line in
                 (self.dir / "judge_blind.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(blind), 8)
        self.assertEqual(sum(1 for b in blind if b["options"] == []), 3)

        result = helpers.run([sys.executable, helpers.LLM_CALL, "--items", "judge_blind.jsonl",
                              "--prompt", "judge-prompt.txt", "--labels", "labels.json",
                              "--dataset", "data/raw/corpus/", "--readme", "data/README.md",
                              "--env", ".env", "--out", "results/runs/judge"], cwd=self.dir)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn(FAKE_KEY, result.stdout + result.stderr)

        out = self.dir / "results" / "runs" / "judge"
        rows = [json.loads(line) for line in (out / "responses.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual([r["id"] for r in rows], [b["id"] for b in blind])
        self.assertTrue(all(r["error"] is None for r in rows))
        self.assertEqual(len(self.server.requests), 8)
        # An answer counts only if it names a label that was offered: one of the pair for a
        # disagreement, any label for an item of the random sample.
        named = {"lovely": "POSITIVE", "awful": "NEGATIVE", "plain": "NEUTRAL"}
        options = {b["id"]: b["options"] for b in blind}
        outside = 0
        for row in rows:
            label = next(named[w] for w in named if w in self.texts[row["id"]])
            if options[row["id"]] and label not in options[row["id"]]:
                label, outside = None, outside + 1
            self.assertEqual(row["label"], label, row["id"])
        # With these labels the disagreements are u1 (POSITIVE/NEGATIVE, lovely), u3
        # (NEGATIVE/NEUTRAL, plain), u5 (POSITIVE/NEUTRAL, awful), u7 (NEUTRAL/POSITIVE,
        # lovely) and u9 (NEGATIVE/POSITIVE, plain): the judge's answer is outside the pair
        # for u5 and u9.
        by_id = {r["id"]: r["label"] for r in rows}
        self.assertEqual([by_id[i] for i in ("u1", "u3", "u5", "u7", "u9")],
                         ["POSITIVE", "NEUTRAL", None, "POSITIVE", None])
        self.assertEqual(outside, 2)

        line = {name: f"{name}: {value['description']}" for name, value in self.LABELS.items()}
        for item, request in zip(blind, self.server.requests):
            content = request["body"]["messages"][-1]["content"]
            self.assertIn(self.texts[item["id"]], content)
            self.assertNotIn("{options}", content)
            self.assertFalse([x for x in content.splitlines() if x.startswith("[")], content)
            offered = item["options"] or list(self.LABELS)
            self.assertIn("\n".join(line[name] for name in offered), content)
            for name in set(self.LABELS) - set(offered):
                self.assertNotIn(line[name], content)
            if item["options"]:
                self.assertEqual(len(item["options"]), 2)
        everything = json.dumps([r["body"] for r in self.server.requests])
        for secret in (self.FIRST, self.SECOND, "judge_key", "sources"):
            self.assertNotIn(secret, everything)

        config = json.loads((out / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(config["n_items"], 8)
        self.assertEqual(config["labels"], "labels.json")
        self.assertEqual(config["counts"], {"sent": 8, "answered": 8, "errors": 0, "no_label": 2})
        self.assertIn("NOTE", result.stdout)


if __name__ == "__main__":
    unittest.main()
