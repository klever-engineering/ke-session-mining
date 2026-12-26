# Session Mining Lab

I built Session Mining Lab to find reusable engineering lessons in coding-agent sessions. The Python CLI reads local JSONL logs, stores redacted text and scoring details in SQLite, and writes a ranked Markdown shortlist for human review.

Built by [Alián Rigñack](https://github.com/arignack).

## Try it with the included fixture

Use Python 3.10+ and a Bash-compatible shell. The demo runs from a fresh checkout with the Python standard library and writes its results to a temporary directory.

```bash
git clone https://github.com/klever-engineering/ke-session-mining.git
cd ke-session-mining

demo_dir=$(mktemp -d)
PYTHONPATH=src python3 -m session_mining.cli \
  --input-root ./tests/fixtures \
  --output-dir "$demo_dir"
cat "$demo_dir/selection.md"
```

The CLI indexes one session. The shortlist ranks `fixture-context-001` first. The sample shows a failed attempt caused by incomplete context, followed by revised instructions and a passing test.

The demo writes two files:

- `selection.md` lists the ranked leads with a score, topic tags, session ID, and a short excerpt.
- `corpus.sqlite` stores redacted user and assistant text, topic tags, and the feature counts behind each score.

## How it works

1. **Parse.** Extract user and assistant messages from Codex-style JSONL and remove common harness envelopes from user messages.
2. **Score.** Apply fixed rules for topic terms, evidence of testing or verification, artifacts such as handoffs, and cues that connect a problem to a follow-up action.
3. **Store and shortlist.** Redact common sensitive strings, write the normalized records and score details to SQLite, and export the highest-ranked leads to Markdown.

Selection runs locally and uses the same scoring rules on every run. Review the source evidence and reproduce the result before treating a shortlisted lead as a reusable lesson.

## Use your own session logs

Replace `./tests/fixtures` with the directory you want to scan and use a fresh output directory outside the input tree. The tool searches for regular JSONL files, skips symlinked inputs, and applies a file-size limit.

The SQLite database and Markdown report can still contain sensitive excerpts after pattern-based redaction. Review both before sharing them. Use synthetic fixtures or a reviewed redacted export for public examples. See the [security policy](SECURITY.md).

## Development

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

- [Source code](src/session_mining/) contains the parser, scoring rules, storage, and CLI.
- [Tests and synthetic fixtures](tests/) cover parsing, scoring, redaction, and report generation.
- [Architecture](docs/architecture.md) and [experiments](experiments/README.md) describe design decisions and repeatable runs.
- The [session-end extraction skill](skill/SKILL.md) describes how to turn reviewed evidence into article leads.

<details>
<summary>Codex setup prompt</summary>

```text
Use this repository as a local session-mining utility. Read README.md and
SECURITY.md first. Run the standard-library tests from the checkout. Pass the
intended session directory via --input-root and a fresh scratch directory via
--output-dir. Inspect corpus.sqlite and selection.md before sharing. Validate
the source evidence before drafting or publishing from a shortlisted lead.
```

</details>
