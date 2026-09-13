# Session Mining Lab

Deterministic tooling for mining coding-agent sessions for reusable engineering
lessons, editorial leads, and candidate Field Notes.

This repository is the companion to the Field Note about capability grounding.
It is staged beside the article while the method evolves. It can later be
promoted to a standalone public repository after security and reproducibility
review.

## What it does

The pipeline:

1. reads JSONL session stores supplied on the command line;
2. extracts user, assistant, and tool messages by role;
3. removes common harness envelopes and redacts obvious private material;
4. stores normalized records in SQLite;
5. scores topic, evidence, artifact, action, and problem-to-verification signals;
6. writes explainable shortlist and editorial-lead reports.

The selector is deterministic. It does not use a language model to decide
which sessions are valuable. Language generation may be used after selection
to draft an article from reviewed evidence.

## Quick start

Requires Python 3.10 or newer and the standard library only.

```bash
python3 -m session_mining.cli \
  --input-root ./tests/fixtures \
  --output-dir ./var/example-run
python3 -m unittest discover -s tests -v
```

The input root may contain any number of `.jsonl` files. Paths are supplied by
the caller and are never embedded in the code or reports as machine-specific
defaults.

## Evidence boundary

The score identifies editorial leads. It does not prove that a session contains
a durable lesson or that a proposed technique works. Review the source record,
confirm the claim, and record what was observed, measured, assumed, unknown,
and still requires validation.

Do not run this against private session stores and publish the output without
review. Use synthetic fixtures or a separately reviewed redacted export for
public examples.

## Layout

```text
src/session_mining/   parser, normalization, scoring, and CLI
tests/                standard-library tests and synthetic fixtures
docs/                 design and reproducibility notes
experiments/          repeatable experiment manifests
skill/                session-end Field Note extraction skill
```

See [docs/architecture.md](docs/architecture.md), [SECURITY.md](SECURITY.md),
and [skill/SKILL.md](skill/SKILL.md) before adapting the pipeline.
