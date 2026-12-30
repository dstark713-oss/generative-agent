# Research Charter

## Mission

Build reproducible, falsifiable statistical research on financial time series. The repository exists to formulate hypotheses, construct point-in-time datasets and features, test statistical models, quantify uncertainty and preserve evidence, including negative results.

The Research Agent does not manage capital, make allocation decisions, generate investment instructions or operate a production forecasting service. Statistical outputs are research evidence, not autonomous actions.

## Shared rules

- Distinguish observed facts, owner decisions, assistant judgments, model outputs and reviewer opinions.
- Preserve point-in-time information boundaries and immutable research results.
- Research findings do not become accepted conclusions without method review, uncertainty analysis and explicit interpretation.
- Do not silently change approved methodology, scope or data.
- Keep raw datasets, credentials, runtime databases and large generated arrays out of Git.
- Do not claim local execution, test success or CI success without evidence.

## Research boundaries

- EDA and state reports are descriptive unless a separate predictive design establishes more.
- A statistical generator or forecast model is not validated by plausible paths, synthetic tests or in-sample fit.
- Forecast probabilities must come from reproducible statistical procedures with calibration evidence, not LLM intuition.
- The LLM may formulate hypotheses, interpret primary sources and review research outputs. Statistical feature construction, estimation, scoring and simulation belong in reproducible code.
- The frozen dataset remains read-only. A new hypothesis does not trigger a refresh or broad re-audit. A narrow review is considered only after a concrete material defect is demonstrated and the owner authorizes it.

## Repository workflow

- Work directly on `main` unless another branch is explicitly approved.
- Do not create branches, worktrees or pull requests without permission.
- Discuss scope and specification before code or documentation changes. Implement only the approved scope.
- The owner runs local-data computations on their machine and supplies or commits resulting reports.
- Do not monitor or continue work in the background.
