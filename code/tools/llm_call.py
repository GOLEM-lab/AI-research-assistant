"""Send items to an LLM through any OpenAI-compatible chat-completions endpoint, and keep
every raw response.

The endpoint comes from .env (LLM_BASE_URL, LLM_MODEL, LLM_API_KEY), so moving from a cloud
model to a local one (Ollama, LM Studio, vLLM, llama.cpp's server) is a change in .env, not in
the code. Before anything is sent, the script reads the row of the dataset in data/README.md
and refuses a server that the "AI services allowed" column does not cover.

Usage, from the project root:

    python code/tools/llm_call.py --items data/processed/items.jsonl \\
        --prompt annotation/prompt.txt --dataset data/raw/tweets/ \\
        --labels annotation/labels.json --runs 3 --out results/runs/2026-12-10_pilot-llama/

    --estimate      count items, requests and approximate tokens, send nothing
    --dry-run       run every check and show the first request, send nothing
    --max-items N   only the first N items (a pilot)
    --system FILE   a system prompt
    --temperature T, --seed S   passed to the server (not every server honours a seed)

Items: JSONL, one object per line, with "text" and an id in "id" or in "meta"."id" (the
format of the ellf templates: {"text": ..., "meta": {"id": ...}}).
Prompt: a text file with {text} where the item goes, and optionally {labels}, which is
replaced by the label scheme (one "LABEL: description" per line), and {options}, replaced by
the item's own "options" (the blind file that agreement.py sample writes for a judge); an item
with no options, such as one of the random sample in that file, gets every label of --labels.
Labels: JSON, an object keyed by label with a "description" for each, or a list of names.

Output, in a new folder that must not exist yet (runs are never overwritten):
    responses.jsonl  one line per item and run: id, run, the label found (or null), the raw
                     response from the server, unedited, or the error
    config.json      model, server host, prompt and label files with their SHA-256, settings
    README.md        the provenance that data/README.md asks for

Only the Python standard library is used. The API key is never printed or written.
"""

from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
ENV_NAMES = ("LLM_BASE_URL", "LLM_MODEL", "LLM_API_KEY")
LEVELS = {"none": 0, "local only": 1, "institutional agreement": 2, "any": 3}


def stop(message: str) -> None:
    print(f"STOP: {message}")
    sys.exit(1)


def read_env(path: Path) -> dict:
    """Values from .env, overridden by the environment."""
    values = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip().strip('"').strip("'")
    for name in ENV_NAMES:
        if os.environ.get(name):
            values[name] = os.environ[name]
    return values


def table_rows(markdown: str, header_word: str) -> tuple[list[str], list[list[str]]]:
    """The header and rows of the first Markdown table whose header contains header_word."""
    lines = markdown.splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith("|") and header_word.lower() in line.lower():
            header = [c.strip() for c in line.strip().strip("|").split("|")]
            rows = []
            for row in lines[i + 2:]:
                if not row.strip().startswith("|"):
                    break
                rows.append([c.strip() for c in row.strip().strip("|").split("|")])
            return header, rows
    return [], []


def clean_path(text: str) -> str:
    return text.strip().strip("`").strip().rstrip("/")


def allowed_level(readme: str, dataset: str) -> tuple[int, str]:
    """The level of "AI services allowed" for the dataset's row in data/README.md."""
    header, rows = table_rows(readme, "AI services allowed")
    if not header:
        stop("data/README.md has no table with an 'AI services allowed' column.")
    col = next(i for i, h in enumerate(header) if "ai services allowed" in h.lower())
    target = clean_path(dataset)
    best = None
    for row in rows:
        if len(row) <= col:
            continue
        path = clean_path(row[0])
        if path and (target == path or target.startswith(path + "/")):
            if best is None or len(path) > len(best[0]):
                best = (path, row[col])
    if best is None:
        stop(f"{dataset} has no row in data/README.md. Add it, with 'AI services allowed', "
             "before sending its data anywhere.")
    cell = best[1].lower()
    for name, level in sorted(LEVELS.items(), key=lambda kv: -len(kv[0])):
        if cell.startswith(name):
            return level, best[1]
    stop(f"The 'AI services allowed' value for {best[0]} is '{best[1]}'. Use one of: none, "
         "local only, institutional agreement: [service], any.")
    return 0, ""


def approved_hosts(readme: str) -> dict:
    """Host -> level, from the 'Approved AI servers' table of data/README.md."""
    header, rows = table_rows(readme, "May receive")
    hosts = {}
    if not header:
        return hosts
    for row in rows:
        if len(row) < 3 or row[0].startswith("["):
            continue
        receive = row[2].lower()
        level = 1 if receive.startswith("local only") else 2 if receive.startswith("institutional") else None
        if level:
            hosts[row[0].strip("`").strip().lower()] = level
    return hosts


def is_local(host: str) -> bool:
    if host == "localhost":
        return True
    if not host:
        return False
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return host.endswith(".localhost")


def server_level(base_url: str, hosts: dict) -> int:
    """1 for this machine or a server approved for local-only data, 2 for a server approved
    under an institutional agreement, 3 for any other server."""
    host = (urllib.parse.urlparse(base_url).hostname or "").lower()
    if is_local(host):
        return 1
    return hosts.get(host, 3)


def check_server(allowed: int, allowed_text: str, server: int, base_url: str) -> None:
    host = urllib.parse.urlparse(base_url).hostname
    if allowed == 0:
        stop(f"data/README.md says this dataset may go to no AI service ('{allowed_text}').")
    if server > allowed:
        stop(f"data/README.md allows '{allowed_text}' for this dataset, and {host} is not "
             "this machine or a server listed for it under 'Approved AI servers'.")


def load_items(path: Path) -> list[dict]:
    items = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        record = json.loads(line)
        item_id = record.get("id", (record.get("meta") or {}).get("id"))
        if item_id is None or "text" not in record:
            stop(f"{path}, line {n}: every item needs 'text' and an id ('id' or meta.id).")
        items.append({"id": str(item_id), "text": record["text"],
                      "options": record.get("options")})
    ids = [item["id"] for item in items]
    if len(set(ids)) != len(ids):
        stop(f"{path}: item ids are not unique.")
    return items


def load_labels(path: Path | None) -> dict:
    if path is None:
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return {str(name): "" for name in data}
    return {str(name): (value or {}).get("description", "") if isinstance(value, dict) else str(value)
            for name, value in data.items()}


def find_label(text: str, labels: dict) -> str | None:
    """The label named in the response: the whole answer, or the only label it mentions."""
    if not labels or text is None:
        return None
    answer = text.strip().strip(".").strip()
    for name in labels:
        if answer.lower() == name.lower():
            return name
    found = [name for name in labels if re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", text, re.I)]
    return found[0] if len(found) == 1 else None


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def post(url: str, key: str, body: dict, timeout: int = 120) -> dict:
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    request = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers=headers)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                raw = response.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as error:
            retry = error.code in (429, 500, 502, 503, 504) and attempt < 3
            detail = "" if retry else error.read().decode("utf-8", errors="replace")[:500]
            error.close()
            if retry:
                time.sleep(2 ** attempt * 2)
                continue
            raise RuntimeError(f"HTTP {error.code}: {detail}") from None
        except OSError as error:  # URLError, a timeout, a dropped connection
            if attempt < 3:
                time.sleep(2 ** attempt * 2)
                continue
            reason = getattr(error, "reason", None) or error or "timed out"
            raise RuntimeError(f"cannot reach the server: {reason}") from None
        try:
            return json.loads(raw)
        except ValueError:
            raise RuntimeError(f"the server's answer is not JSON: {raw[:200]!r}") from None
    raise RuntimeError("no response after 4 attempts")


def main() -> None:
    parser = argparse.ArgumentParser(description="Send items to an OpenAI-compatible endpoint.")
    parser.add_argument("--items", required=True, type=Path)
    parser.add_argument("--prompt", required=True, type=Path)
    parser.add_argument("--dataset", required=True,
                        help="the dataset's 'Folder or file' in data/README.md")
    parser.add_argument("--out", type=Path, help="a new folder under results/runs/")
    parser.add_argument("--labels", type=Path)
    parser.add_argument("--system", type=Path)
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--temperature", type=float)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--max-items", type=int)
    parser.add_argument("--estimate", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--readme", type=Path, default=ROOT / "data" / "README.md",
                        help=argparse.SUPPRESS)
    parser.add_argument("--env", type=Path, default=ROOT / ".env", help=argparse.SUPPRESS)
    args = parser.parse_args()

    for path in (args.items, args.prompt, args.labels, args.system, args.readme):
        if path is not None and not path.exists():
            stop(f"{path} does not exist.")
    if args.runs < 1:
        stop("--runs must be 1 or more.")
    if not (args.estimate or args.dry_run):
        if args.out is None:
            stop("give --out, a new folder under results/runs/.")
        if args.out.exists():
            stop(f"{args.out} exists already. Runs are never overwritten: choose a new folder.")

    items = load_items(args.items)
    if args.max_items is not None:
        if args.max_items < 1:
            stop("--max-items must be 1 or more.")
        items = items[: args.max_items]
    labels = load_labels(args.labels)
    template = args.prompt.read_text(encoding="utf-8")
    if "{text}" not in template:
        stop(f"{args.prompt} has no {{text}} placeholder.")
    system = args.system.read_text(encoding="utf-8") if args.system else None
    label_text = "\n".join(f"{name}: {desc}".rstrip(": ") for name, desc in labels.items())
    if "{options}" in template and not labels:
        lacking = [item["id"] for item in items if not item["options"]]
        if lacking:
            stop(f"{args.prompt} has {{options}}, but {len(lacking)} item(s) have no 'options', "
                 f"e.g. {lacking[0]}, and there is no --labels file to offer instead.")

    def messages(item: dict) -> list[dict]:
        options = "\n".join(f"{name}: {labels.get(name, '')}".rstrip(": ")
                            for name in (item["options"] or list(labels)))
        content = (template.replace("{labels}", label_text).replace("{options}", options)
                   .replace("{text}", item["text"]))
        return ([{"role": "system", "content": system}] if system else []) + \
               [{"role": "user", "content": content}]

    requests = len(items) * args.runs
    chars = sum(len(json.dumps(messages(item))) for item in items) * args.runs
    print(f"{len(items)} items x {args.runs} run(s) = {requests} requests, "
          f"about {chars // 4:,} input tokens (4 characters per token)")
    if args.estimate:
        print("Estimate only: nothing sent. Multiply by the price per token of the service.")
        return

    env = read_env(args.env)
    base_url, model, key = (env.get(name, "") for name in ENV_NAMES)
    if not base_url or not model:
        stop("LLM_BASE_URL and LLM_MODEL must be set in .env.")
    if urllib.parse.urlparse(base_url).scheme not in ("http", "https"):
        stop(f"LLM_BASE_URL must begin with http:// or https:// (it is '{base_url}').")
    readme = args.readme.read_text(encoding="utf-8")
    allowed, allowed_text = allowed_level(readme, args.dataset)
    server = server_level(base_url, approved_hosts(readme))
    check_server(allowed, allowed_text, server, base_url)
    host = urllib.parse.urlparse(base_url).hostname
    print(f"OK    {args.dataset}: '{allowed_text}'; server {host} is allowed")

    url = base_url.rstrip("/") + "/chat/completions"
    settings = {k: v for k, v in (("temperature", args.temperature), ("seed", args.seed)) if v is not None}
    if args.dry_run:
        print("Dry run: nothing sent. First request:")
        print(json.dumps({"model": model, "messages": messages(items[0]) if items else [],
                          **settings}, ensure_ascii=False, indent=2))
        return

    args.out.mkdir(parents=True)
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    counts = {"sent": 0, "answered": 0, "errors": 0, "no_label": 0}
    usage = {"prompt_tokens": 0, "completion_tokens": 0}
    with (args.out / "responses.jsonl").open("w", encoding="utf-8") as out:
        for run in range(1, args.runs + 1):
            for item in items:
                body = {"model": model, "messages": messages(item), **settings}
                record = {"id": item["id"], "run": run, "label": None, "response": None, "error": None}
                counts["sent"] += 1
                try:
                    response = post(url, key, body)
                    record["response"] = response
                    text = response["choices"][0]["message"]["content"]
                    counts["answered"] += 1
                    reported = response.get("usage")
                    for name in usage:
                        try:
                            usage[name] += int(reported.get(name) or 0)
                        except (AttributeError, TypeError, ValueError):
                            pass  # token counts are a convenience; a server may omit them
                    # A judge's answer counts only if it is one of the labels it was offered.
                    offered = ({name: labels.get(name, "") for name in item["options"]}
                               if item["options"] else labels)
                    if offered:
                        record["label"] = find_label(text, offered)
                        counts["no_label"] += record["label"] is None
                except (RuntimeError, KeyError, IndexError, TypeError) as error:
                    record["error"] = str(error)
                    counts["errors"] += 1
                out.write(json.dumps(record, ensure_ascii=False) + "\n")
                out.flush()
            print(f"run {run}: done")
    finished = datetime.now(timezone.utc).isoformat(timespec="seconds")

    config = {
        "model": model, "server": host, "endpoint": "/chat/completions",
        "items": str(args.items), "items_sha256": sha256(args.items), "n_items": len(items),
        "prompt": str(args.prompt), "prompt_sha256": sha256(args.prompt),
        "system": str(args.system) if args.system else None,
        "labels": str(args.labels) if args.labels else None,
        "labels_sha256": sha256(args.labels) if args.labels else None,
        "runs": args.runs, "settings": settings, "dataset": args.dataset,
        "ai_services_allowed": allowed_text, "started": started, "finished": finished,
        "counts": counts, "usage": usage,
    }
    (args.out / "config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    (args.out / "README.md").write_text(
        f"# Run {args.out.name}\n\n"
        f"- Model: {model}, at {host} (OpenAI-compatible chat completions)\n"
        f"- Dates: {started} to {finished} (UTC)\n"
        f"- Settings: {json.dumps(settings) if settings else 'server defaults'}\n"
        f"- Prompt: {args.prompt} (SHA-256 {config['prompt_sha256'][:12]})"
        f"{'; system prompt ' + str(args.system) if args.system else ''}\n"
        f"- Items: {len(items)} from {args.items}; runs per item: {args.runs}\n"
        f"- Requests sent: {counts['sent']}; answered: {counts['answered']}; "
        f"errors: {counts['errors']}; answers with no label found: {counts['no_label']}\n"
        f"- Tokens reported by the server: {usage['prompt_tokens']} in, {usage['completion_tokens']} out\n"
        f"- Cost and energy: [fill in]\n"
        f"- Raw responses: responses.jsonl, unedited\n", encoding="utf-8")
    print(f"Sent {counts['sent']}, answered {counts['answered']}, errors {counts['errors']}, "
          f"no label found {counts['no_label']}. Saved in {args.out}")
    if counts["errors"] or counts["no_label"]:
        print("NOTE  some requests failed or gave no label: see responses.jsonl before using the run.")


if __name__ == "__main__":
    main()
