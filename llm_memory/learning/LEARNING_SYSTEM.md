# Research Learning System

Memory preserves context. Learning measures whether research hypotheses, methods and forecasts improve.

## Pre-result record

Every research run starts with an immutable record containing:
- run ID and intended inference;
- hypothesis and competing explanation;
- source commit and method/config version;
- universe, data vintage and cutoff;
- target, horizon and forecast origin schedule;
- candidate and baseline definitions;
- primary metrics, statistical tests and rejection criteria.

## Matured evaluation

When outcomes mature, record:
- proper scores and calibration diagnostics;
- uncertainty intervals and effective support;
- results by horizon, series and predeclared state;
- multiplicity adjustment;
- robustness and sensitivity;
- negative, null and unresolved findings;
- practical implications limited to the evidence.

Never rewrite the hypothesis or method after seeing outcomes. Method changes are versioned and retested.

## Attribution

Separate:
- data/vintage issues;
- feature construction and leakage;
- estimation/model misspecification;
- dependence and path-generation error;
- scoring/inference error;
- implementation and reproducibility defects.

A plausible report is not evidence that code is correct. Correct code is not evidence that a model is valid. Synthetic tests establish invariants, not predictive utility.

## Learning priority

Research priorities respond to reproducibility, predictive improvement, calibration, robustness, practical value, research cost and the value of reliably rejecting weak methods. Positive results are not automatically rewards; negative results can be valuable.

## Record locations

- Research methods and results: `docs/research/`.
- Chronological research events: `docs/JOURNAL.md`.
- Durable learning records: `learning/research/` and `learning/shared/`.
- Assistant collaboration rules: `llm_memory/assistant/WORKING_MODEL.md`.

Promote only stable, reusable conclusions into role memory. Do not turn memory into a transcript archive.
