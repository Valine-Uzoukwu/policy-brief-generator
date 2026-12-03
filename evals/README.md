# Evaluations

- `datasets/` holds the golden set: source documents with hand-checked facts, plus
  unanswerable questions for refusal tests.
- `runners/` holds the eval scripts.
- `results/` holds scored runs, so a prompt or model change can be compared against
  the last run.

Planned metrics: fact accuracy, grounding (does the cited section support the claim),
and refusal rate on questions the document does not answer.
