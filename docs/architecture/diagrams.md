# Architecture Diagrams

**Status:** architecture draft v0.1  
**Date:** 2026-12-26  
All diagrams are editable Mermaid source. Monochrome styling is intentional.

## 1. System context

```mermaid
flowchart LR
    Owner[Owner]
    Sources[External evidence sources]
    Quant[Quant signals]
    Agent[Generative Agent]
    Archive[Frozen pipeline archive]
    Reports[Forecasts and allocation analysis]

    Owner -->|Objectives, constraints, approvals| Agent
    Sources -->|Market, macro, issuer and policy data| Agent
    Quant -->|Optional evidence and candidate discovery| Agent
    Archive -.->|Read-only knowledge, no runtime dependency| Agent
    Agent -->|Auditable decision support| Reports
    Reports --> Owner
    Owner -->|Review and approval gates| Agent
```

## 2. Logical architecture

```mermaid
flowchart TB
    subgraph Inputs
        MD[Market data]
        Macro[Macro and policy data]
        Issuer[Issuer and sector evidence]
        Quant[Quant signals]
        Meta[Instrument and calendar metadata]
    end

    subgraph Reasoning["Evidence and reasoning"]
        DF[Data Foundation]
        World[World Representation]
        Causal[Causal and Dependency Research]
        Forecast[Probabilistic Forecasting]
        Contract[Validated Forecast Contract]
    end

    subgraph Quantitative["Quantitative generation and evaluation"]
        Paths[Joint Path Generator]
        Audit[Path and Distribution Audit]
        Search[Portfolio Search]
    end

    subgraph Learning["Calibration and governance"]
        Realized[Realized Outcomes]
        Calibration[Forecast Calibration]
        Diagnostics[Failure Diagnosis]
        Governance[Governance and Orchestration]
        Store[(Immutable Forecast Vintages)]
    end

    MD --> DF
    Macro --> DF
    Issuer --> DF
    Meta --> DF
    Quant --> World
    DF --> World
    World --> Causal
    Causal --> Forecast
    World --> Forecast
    Forecast --> Contract
    Contract --> Paths
    Paths --> Audit
    Audit --> Search
    Search --> Governance
    Contract --> Store
    Paths --> Store
    Search --> Store
    Governance --> Store
    Realized --> Calibration
    Store --> Calibration
    Calibration --> Diagnostics
    Diagnostics --> Governance
    Governance -.->|Approved changes only| World
    Governance -.->|Approved changes only| Forecast
    Governance -.->|Approved changes only| Paths
```

## 3. Forecast production sequence

```mermaid
sequenceDiagram
    autonumber
    actor Owner
    participant Orchestrator
    participant Data as Data Foundation
    participant World as World Model
    participant Research as Dependency Research
    participant LLM as Forecast Reasoner
    participant Validator as Contract Validator
    participant Generator as Path Generator
    participant Portfolio as Portfolio Search
    participant Store as Forecast Store

    Owner->>Orchestrator: Start forecast cycle / objectives
    Orchestrator->>Data: Refresh and validate point-in-time inputs
    Data-->>Orchestrator: Data readiness + provenance
    Orchestrator->>World: Build dated world snapshot
    World-->>Orchestrator: State, evidence, conflicts, unknowns
    Orchestrator->>Research: Map transmission and dependencies
    Research-->>Orchestrator: Supported mechanisms + uncertainty
    Orchestrator->>LLM: Construct probabilistic forecast
    LLM-->>Orchestrator: Scenarios, event distributions, assumptions
    Orchestrator->>Validator: Validate schema and evidence trace
    Validator-->>Orchestrator: Valid / degraded / rejected
    alt Contract valid
        Orchestrator->>Generator: Generate joint 240-session paths
        Generator-->>Orchestrator: Path ensemble + simulation diagnostics
        Orchestrator->>Portfolio: Evaluate allocation candidates
        Portfolio-->>Orchestrator: Frontier, constraints, trade-offs
        Orchestrator->>Store: Persist immutable forecast vintage and outputs
        Orchestrator-->>Owner: Decision-support report
    else Contract invalid or evidence blocked
        Orchestrator->>Store: Persist failure and diagnostic record
        Orchestrator-->>Owner: Degraded / blocked / abstain report
    end
```

## 4. Five-session calibration loop

```mermaid
flowchart TD
    Vintage[Stored forecast vintage]
    Wait[Five trading sessions elapse]
    Align[Align realized data by instrument calendar]
    Score[Score distributions and event forecasts]
    Compare[Compare by horizon, instrument, regime and model version]
    Classify{Material forecast error?}
    Close[Record calibration result]
    Diagnose[Diagnose data, state, model, parameter or generator failure]
    Proposal[Create evidence-backed improvement proposal]
    Approval{Owner approval required and granted?}
    Change[Versioned methodology or model change]
    NoChange[Keep current version; continue monitoring]

    Vintage --> Wait --> Align --> Score --> Compare --> Classify
    Classify -->|No| Close
    Classify -->|Yes| Diagnose --> Proposal --> Approval
    Approval -->|Yes| Change --> Close
    Approval -->|No| NoChange --> Close
```

## 5. Forecast uncertainty decomposition

```mermaid
flowchart TB
    Evidence[Point-in-time evidence]
    Models[Candidate world and forecast models]
    Parameters[Parameter and state uncertainty]
    Epistemic[Epistemic uncertainty]
    Conditional[Outcome distribution conditional on model/state]
    Aleatory[Aleatory uncertainty]
    Paths[Generated path ensemble]
    MC[Monte Carlo estimation error]

    Evidence --> Models
    Models --> Parameters
    Models --> Conditional
    Parameters --> Epistemic
    Conditional --> Aleatory
    Aleatory --> Paths
    Paths --> MC
    Epistemic -.->|Must remain separately reported| Paths
```

## 6. Responsibility boundaries

```mermaid
flowchart LR
    subgraph LLM["LLM: reasoning and synthesis"]
        A[Interpret evidence]
        B[Explain world states]
        C[Propose causal mechanisms]
        D[Construct evidence-backed forecast]
        E[Diagnose forecast failures]
    end

    subgraph Quant["Statistical and computational layer"]
        F[Estimate empirical distributions]
        G[Fit and compare quantitative models]
        H[Validate forecast contract]
        I[Generate joint paths]
        J[Score calibration and portfolios]
    end

    A --> B --> C --> D
    D --> H
    F --> D
    G --> D
    H --> I --> J
    J --> E
    E --> A
```

The LLM does not get to bypass quantitative validation by writing persuasive prose. The computational layer does not get to decide the economic meaning of the world by itself.
