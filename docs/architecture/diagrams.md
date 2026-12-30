# Research Architecture Diagrams

All diagrams are editable Mermaid source and describe the Research Only repository.

## 1. Research context

```mermaid
flowchart LR
    Owner[Owner] -->|Research questions and approvals| Research[Research workflow]
    Sources[Exchange and public sources] --> Data[Data foundation]
    Archive[Frozen knowledge archive] -.->|Read-only context| Research
    Data --> Research
    Research --> Methods[Statistical methods]
    Methods --> Validation[Walk-forward validation]
    Validation --> Reports[Reports and evidence]
    Reports --> Owner
```

## 2. Research lifecycle

```mermaid
flowchart TB
    Data[Point-in-time data] --> Panel[Research panel]
    Panel --> EDA[Descriptive diagnostics]
    EDA --> Hypothesis[Falsifiable hypothesis]
    Hypothesis --> Method[Statistical method]
    Method --> Synthetic[Synthetic invariants]
    Synthetic --> WF[Chronological walk-forward]
    WF --> Scores[Proper scores and calibration tests]
    Scores --> Uncertainty[Block bootstrap and multiplicity]
    Uncertainty --> Report[Report and interpretation]
    Report --> Learning[Research learning]
    Learning -.->|New question only| Hypothesis
```

## 3. Validation boundary

```mermaid
flowchart LR
    Code[Correct implementation] --> Synthetic[Synthetic tests]
    Data[Observed historical data] --> WF[Walk-forward experiment]
    Synthetic -->|Does not establish| Validity[Empirical model validity]
    WF --> Validity
    Validity --> Decision[Research verdict]
```

## 4. Point-in-time walk-forward

```mermaid
sequenceDiagram
    participant Data as Frozen Data
    participant Runner as Research Runner
    participant Model as Statistical Method
    participant Score as Scoring Layer
    participant Owner

    Data->>Runner: Historical observations
    Runner->>Model: History truncated at origin t
    Model-->>Runner: Forecast ensemble for t+1...t+h
    Runner->>Score: Forecast + matured future outcome
    Score-->>Runner: Proper scores, calibration and diagnostics
    Runner->>Owner: Reproducible report and limitations
```
