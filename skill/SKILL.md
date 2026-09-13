---
name: session-article-draft
description: Extract a source-grounded article draft from a coding-agent session when the user says the session will end or asks to finish the session. Use when the user says "it will end the session", "end this session", or equivalent, and pass the configured drafts path as the destination.
argument-hint: "drafts-path=<relative path>"
---

# Session Article Draft

Create a candidate article from the current coding-agent session before the
session ends. The destination is configuration, not a guessed location.

## Trigger and configuration

Trigger when the user says the session will end, asks to end or finish the
session, or explicitly requests an article draft. Require a configured destination:

```text
/session-article-draft drafts-path=content/drafts/<collection>
```

If the skill is invoked without a destination, ask where drafts should be
written before creating a file. Treat the path as a user-provided relative
path, and preserve existing files in it.

## Decision gate

Do not create an article merely because the session was long or technically
busy. First identify a candidate lesson and check:

1. What concrete problem, decision, failure, or improvement occurred?
2. What changed in the session because of it?
3. What evidence supports the lesson?
4. Is there enough material to explain the mechanism without invention?
5. Is the lesson materially different from nearby existing drafts?

If the answer to the evidence or material question is no, report that no draft
was created and explain what is missing. A repetition may be useful as a source
for an existing article, but it is not automatically a new article.

## Drafting workflow

1. Read the nearest `VOICE.md` and repository instructions.
2. Inspect the current session and any explicitly supplied artifacts.
3. Separate observed facts, measured results, assumptions, unknowns, and next
   validation. Never convert an assumption into a result.
4. Compare the candidate against existing drafts by title, topic, mechanism,
   and lesson. Use exact or normalized phrase matches as a warning, not as a
   semantic verdict.
5. Write one Markdown draft under the configured destination with relative
   links only.
6. Start with two or three short paragraphs explaining the situation, why the
   note exists, and what question it answers.
7. Explain the mechanism before naming prompt engineering, context
   engineering, harness engineering, loop engineering, or another label.
8. Add a worked example, recommendation, caution, limit, and validation step
   when the source supports them. Add a diagram or table only when it reduces
   the reader's effort.
9. Add official first-party references when a product behavior, API, or named
   workflow needs verification. Use the configured site UTM convention.
10. Run `scripts/validate_draft.py` and report the result.

## Publication boundary

The skill creates a draft for consideration. It does not publish, deploy,
commit, or create an external repository. Keep private paths, credentials,
customer information, internal domains, and raw confidential transcripts out
of the draft. If a public fixture or companion repository would materially
improve reproducibility, record that as a next step and stage it beside the
article according to the repository policy.
