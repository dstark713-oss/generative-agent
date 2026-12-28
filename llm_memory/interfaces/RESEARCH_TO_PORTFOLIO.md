# Research-to-Portfolio Interface Contract

## Purpose

Define how Research Agent evidence becomes eligible for Portfolio Agent use without creating circular validation or silently changing portfolio policy.

## Core rule

A research result is not an accepted portfolio input merely because it is committed, statistically significant, mentioned in a report or available in the repository.

Research Agent produces a candidate evidence/model release. Portfolio Agent may use it as decision evidence only after the owner has explicitly accepted the release for that use.

## Release lifecycle

1. **Work in progress** — hypothesis, method or implementation is being developed. Not a portfolio input.
2. **Reported** — results and limitations are documented. Still not automatically accepted.
3. **Proposed for acceptance** — Research Agent provides a versioned release record with evidence and intended use.
4. **Accepted** — owner explicitly approves the release for a defined Portfolio Agent use.
5. **Deprecated or superseded** — a later owner-approved release replaces or withdraws it. Historical decisions retain the version they used.

No agent may advance a release to Accepted on its own authority.

## Minimum release record

Each proposed release should identify:

- release ID and version;
- source commit and relevant report/method paths;
- question and intended use;
- universe, data vintage and as-of boundary;
- validation design and test status;
- quantitative results and uncertainty;
- known limitations and prohibited interpretations;
- owner acceptance status and date, once granted.

A release may be a research report, model, feature, probability estimator or other reusable evidence artifact. Descriptive research must be labelled descriptive and must not be presented as a calibrated forecast.

## Portfolio feedback to Research

Portfolio Agent may submit:
- a question that current evidence cannot answer;
- a documented limitation affecting a decision;
- a forecast/decision error attribution;
- a request for a new experiment.

These are research inputs, not permission to change a method, code, data or portfolio policy. Research Agent proposes the experiment and obtains the required owner approval.

## Independence and anti-circularity

- Portfolio outcomes do not retroactively validate the research method that informed them.
- Research reports do not cite portfolio adoption as proof of predictive validity.
- A model's chronological predictive utility must be assessed using its own predeclared evaluation protocol.
- Portfolio decision quality and research-model quality are evaluated separately.
- Both roles preserve the exact versions and information available at each decision time.

## Current status

No new model release is accepted by this document. Stage 3A scale-shape is complete and its owner-data report has been reviewed. Full-sample conditional-shape inference is unresolved (no Holm-adjusted primary difference rejection and no TOST equivalence finding). A positive prequential CRPS observation on RGBI/RGBITR is exploratory, with mixed quantile-loss evidence and no multiplicity correction across instruments/scores. RGBI/RGBITR are related bond-index variants, not independent replications.

The bond-domain observation remains a research candidate, not an accepted Portfolio Agent input. The approved research sequence continues through robustness/effective-support assessment, a coherent daily-process baseline and aggregation closure/path validation. Direct generator relevance is not established until the candidate process improves empirical multi-horizon distributions/path behaviour against the simpler scale-only baseline. No release may advance to Accepted without explicit owner approval.


## Learning feedback contract

Research Agent receives forecast-score diagnostics and documented economic utility of accepted research releases. Portfolio Agent receives matured forecast scores and realized portfolio/benchmark scorecards. Each feedback item must link source run/forecast/decision ID, timestamps, data vintage, method/code version, score, baseline comparison and attribution.

Portfolio returns do not validate a research method. Research statistical significance does not prove that a portfolio allocation is economically useful. Neither role may rewrite the original forecast, decision, hypothesis or realized outcome.
