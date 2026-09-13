#!/usr/bin/env python3
"""Index JSONL coding-agent sessions and write explainable editorial leads."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sqlite3
from pathlib import Path

TOPICS = {
    "ai-engineering": ["ai engineer", "coding agent", "agentic", "software factory"],
    "context-engineering": ["context", "handoff", "memory", "code map", "context window"],
    "harness-engineering": ["harness", "acceptance criteria", "guardrail", "agent-friendly", "eval"],
    "loop-engineering": ["retry", "feedback loop", "iteration", "reproduce", "diagnose", "stop condition"],
    "prompt-engineering": ["prompt", "structured output", "system prompt", "instruction", "counterexample"],
    "agentic-workflows": ["workflow", "worker", "orchestrator", "queue", "parallel", "delegat"],
    "engineering-practice": ["root cause", "postmortem", "trade-off", "regression", "incident"],
}
EVIDENCE = ["test", "verify", "verified", "reproduc", "observed", "error", "failure", "fixed", "patch", "diff", "command"]
ARTIFACTS = ["readme", "agents.md", "handoff", "receipt", "fixture", "schema", "map", "manifest", "report"]
ACTIONS = ["inspect", "narrow", "revise", "preserve", "reproduce", "verify", "compare", "reject", "resume", "stop", "measure"]
NOISE = ["generate a concise ui title", "you are a helpful assistant", "write a short title"]
PRIVATE = re.compile(r"(?:/home/[^\s`'\"]+|/media/[^\s`'\"]+|[A-Za-z]:\\[^\s`'\"]+)")
MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_LINE_BYTES = 2 * 1024 * 1024
MAX_SESSION_TEXT = 8 * 1024 * 1024


def text_of(value: object, depth: int = 0) -> str:
    if depth > 32:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "\n".join(text_of(item, depth + 1) for item in value)
    if isinstance(value, dict):
        for key in ("text", "input_text", "output_text", "command", "cmd"):
            if key in value:
                return text_of(value[key], depth + 1)
    return ""


def payload_text(payload: dict) -> str:
    return text_of(payload.get("content") or payload.get("message") or payload.get("text") or payload.get("command"))


def redact(value: str) -> str:
    value = PRIVATE.sub("[local path]", value)
    value = re.sub(r"https?://[^\s)]+", "[external URL]", value)
    value = re.sub(r"[\w.+-]+@[\w.-]+", "[email]", value)
    value = re.sub(r"(?i)\b(?:token|password|secret|api[_ -]?key)\b[^\n]{0,100}", "[credential detail removed]", value)
    return value


def clean_user(value: str) -> str:
    value = re.sub(r"(?s)<(?:INSTRUCTIONS|environment_context)>.*?</(?:INSTRUCTIONS|environment_context)>", " ", value)
    return re.sub(r"(?m)^# (?:AGENTS\.md instructions|My request for Codex):?\s*", "", value).strip()


def hits(value: str, terms: list[str]) -> int:
    lower = value.lower()
    return sum(len(re.findall(r"(?<!\w)" + re.escape(term) + r"(?!\w)", lower)) for term in terms)


def features(user: str, assistant: str) -> tuple[int, dict[str, int], list[str]]:
    combined = f"{user}\n{assistant}"
    topic_counts = {name: hits(combined, terms) for name, terms in TOPICS.items()}
    evidence = hits(combined, EVIDENCE)
    artifacts = hits(combined, ARTIFACTS)
    actions = hits(combined, ACTIONS)
    sequence = sum(bool(re.search(pattern, combined, re.I)) for pattern in (
        r"\b(?:before|after|then)\b", r"\b(?:because|therefore|so that)\b",
        r"\b(?:what changed|root cause|durable lesson)\b", r"```",
    ))
    noise = hits(user, NOISE)
    topics = [name for name, count in topic_counts.items() if count]
    score = (sum(min(count, 6) * 3 for count in topic_counts.values())
             + min(evidence, 12) * 2 + min(artifacts, 8) * 2
             + min(actions, 8) + sequence * 4 + min(12, len(combined) // 5000)
             - noise * 8)
    detail = {**topic_counts, "evidence": evidence, "artifacts": artifacts,
              "actions": actions, "sequence": sequence, "noise": noise}
    return score, detail, topics


def read_session(path: Path) -> tuple[str, str, str]:
    user: list[str] = []
    assistant: list[str] = []
    session_id = path.stem
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if len(line.encode("utf-8", errors="replace")) > MAX_LINE_BYTES:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(row, dict):
                continue
            payload = row.get("payload") or {}
            if not isinstance(payload, dict):
                continue
            if row.get("type") == "session_meta":
                session_id = str(payload.get("id") or payload.get("session_id") or session_id)
            if row.get("type") not in {"response_item", "event_msg"}:
                continue
            role = payload.get("role")
            text = payload_text(payload)
            if role == "user":
                user.append(text)
            elif role == "assistant":
                assistant.append(text)
    return session_id, clean_user("\n\n".join(user))[:MAX_SESSION_TEXT], "\n\n".join(assistant)[:MAX_SESSION_TEXT]


def run(roots: list[Path], output: Path) -> int:
    if output.is_symlink():
        raise ValueError("output directory must not be a symlink")
    output.mkdir(parents=True, exist_ok=True)
    db_path = output / "corpus.sqlite"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.executescript("""
    CREATE TABLE sessions (
      id TEXT PRIMARY KEY, session_id TEXT, source_label TEXT, user_text TEXT, assistant_text TEXT,
      score INTEGER, features_json TEXT, topics TEXT, content_sha256 TEXT
    );
    CREATE INDEX idx_sessions_score ON sessions(score DESC);
    """)
    rows: list[tuple] = []
    paths = sorted(path for root in roots if root.exists() and not root.is_symlink() for path in root.rglob("*.jsonl")
                   if not path.is_symlink() and path.is_file() and path.stat().st_size <= MAX_FILE_BYTES)
    for path in paths:
        try:
            sid, user, assistant = read_session(path)
        except OSError:
            continue
        score, detail, topics = features(user, assistant)
        record_id = hashlib.sha256(str(path).encode("utf-8")).hexdigest()
        safe_user, safe_assistant = redact(user), redact(assistant)
        rows.append((record_id, sid, path.name, safe_user, safe_assistant, score, json.dumps(detail, sort_keys=True), ",".join(topics), hashlib.sha256((safe_user + safe_assistant).encode()).hexdigest()))
    conn.executemany("INSERT INTO sessions VALUES (?,?,?,?,?,?,?,?,?)", rows)
    conn.commit()
    leads = conn.execute("SELECT session_id, source_label, score, topics, user_text, features_json FROM sessions WHERE score >= 20 ORDER BY score DESC, session_id LIMIT 120").fetchall()
    report = ["# Deterministic session selection", "", f"Session files indexed: {len(paths)}", f"Sessions stored: {len(rows)}", "", "The score is an explainable editorial lead, not a publication decision.", "", "| Rank | Score | Topics | Session | Lead |", "|---:|---:|---|---|---|"]
    for rank, (sid, source, score, topics, user, detail) in enumerate(leads, 1):
        lead = html.escape(' '.join(user.split())[:280], quote=False).replace("|", "\\|").replace("`", "\\`")
        report.append(f"| {rank} | {score} | {topics} | `{sid.replace('`', '')}` | {lead} |")
    report_path = output / "selection.md"
    if report_path.is_symlink():
        report_path.unlink()
    report_path.write_text("\n".join(report) + "\n", encoding="utf-8")
    conn.close()
    return len(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-root", action="append", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    print(f"indexed {run(args.input_root, args.output_dir)} session files")


if __name__ == "__main__":
    main()
