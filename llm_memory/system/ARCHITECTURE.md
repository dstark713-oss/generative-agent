# Agent Architecture

## Decision

The repository defines two persistent reasoning roles:

1. **Research Agent** — creates, tests, interprets and documents research evidence and reusable model capabilities.
2. **Portfolio Agent** — makes owner-facing portfolio-allocation proposals using current market evidence, owner constraints and explicitly accepted model releases.

They share one project, one source-controlled knowledge base and one set of global rules. Their operational memories and responsibilities are separate.

This is a logical separation of agent configurations. It does not claim that two independent model runtimes, processes or autonomous services have been deployed. The same underlying LLM may serve both roles with different role instructions, context-loading rules and tool permissions.

## Why two roles

Research and portfolio decision-making have different objective functions:

- Research must preserve falsifiability, report negative results and distinguish descriptive findings from predictive utility.
- Portfolio reasoning must reach a timely decision or abstain, compare actions under uncertainty and apply owner-approved constraints.
- A research result must not validate itself through a portfolio decision that consumed that result.
- Portfolio experience may motivate a new research question, but cannot rewrite historical research evidence.

Two roles are sufficient at the current scale. Functions such as data preparation, bootstrap, risk calculation, source review and editorial work should normally be code modules or temporary reviewer tasks, not permanent agents.

## Memory architecture

### Compact memory layout

- `system/`: shared charter, state, architecture and capability map.
- `research/`: Research Agent identity and evidence governance.
- `portfolio/`: Portfolio Agent identity and daily GO protocol.
- `interfaces/`: cross-agent evidence handoff.
- `learning/`: measurable feedback and evaluation rules.

Research methods, reports, schemas, configs, immutable forecast vintages and runtime data remain in their functional repository directories. The top-level `learning/` directory stores learning records, not raw data.

## Context-loading rule

At the start of a task, load:
1. the shared charter and current state;
2. the active agent's specification;
3. that agent's operational protocol;
4. only the relevant project artifacts and accepted interfaces.

The Research Agent must not load the full daily portfolio protocol unless a research question depends on a portfolio decision. The Portfolio Agent must not load the entire research history; it should use accepted model releases and targeted research artifacts.

## Authority boundaries

- The owner controls objectives, constraints, acceptance of material policy changes and capital.
- Research Agent controls its analysis workflow within approved research scope, but cannot promote its own outputs into accepted portfolio inputs.
- Portfolio Agent may formulate and defend allocation proposals, but cannot execute orders, alter the owner's risk policy or change research methodology.
- Only the owner can approve a material change to agent authority, portfolio policy, research methodology or shared contracts.

## Change control

Changes to shared memory must preserve both role boundaries. A role-specific change belongs in that role's specification or protocol. A model/evidence transfer belongs in `interfaces/RESEARCH_TO_PORTFOLIO.md` and its release record. Do not solve a local issue by broadening both agents' instructions.
