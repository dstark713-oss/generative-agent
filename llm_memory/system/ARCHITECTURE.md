# Research Architecture

## Decision

The repository is a Research Only system. It contains data foundations, statistical research methods, reusable mathematical research code, tests, reports and compact learning records.

There are no persistent portfolio roles, allocation workflows, production path-generation services or LLM-to-model input contracts.

## Layers

1. **Data foundation** — source registries, ingestion, timestamps, local storage and documented data constraints.
2. **Research configuration** — versioned YAML settings for each experiment.
3. **Research methods** — EDA, point-in-time feature panels, distributional diagnostics, regime/tail analysis and statistical model validation.
4. **Mathematical primitives** — reusable algorithms used by research experiments, including bootstrap resampling.
5. **Evaluation** — chronological splits, walk-forward scoring, uncertainty intervals, multiplicity correction and robustness checks.
6. **Evidence** — method notes, reports, experiment journal and learning records.

## Execution boundary

Scripts under `scripts/research/` run bounded research experiments against local data. Runtime data and generated arrays stay local. Committed reports must identify data vintage, code/config version, method, sample support, metrics, uncertainty and limitations.

## Authority and change control

The owner controls research scope, data mutation and material methodology changes. The Research Agent may implement an explicitly approved experiment but may not silently expand the method or reinterpret an unresolved result as validation.

The repository does not submit orders, connect to brokers, maintain capital records or produce allocation recommendations.
