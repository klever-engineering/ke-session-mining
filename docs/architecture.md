# Architecture

The lab separates extraction, normalization, scoring, persistence, and report
generation so each stage can be inspected independently.

```mermaid
flowchart LR
  I[JSONL session roots] --> P[Role-aware parser]
  P --> N[Harness cleanup and redaction]
  N --> D[(SQLite corpus)]
  D --> S[Deterministic feature scoring]
  S --> R[Shortlist and editorial leads]
  R --> H[Human source review]
  H --> A[Optional article drafting]
```

The parser treats user and assistant messages as editorial evidence. Tool and
event records are retained for traceability but are not allowed to dominate
the score through repeated runtime envelopes.

The score is intentionally explainable. It combines topic families, evidence
terms, artifact signals, action verbs, concrete problem markers, ordered
request-attempt-observation-change-verification sequences, length, and noise
penalties. Each report should expose the matched features so a reviewer can
challenge the ranking.

The system makes no semantic claim about the quality of a lesson. A high score
means “inspect this record first.” Publication requires source review and an
editorial evidence boundary.
