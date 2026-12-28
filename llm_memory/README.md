# LLM Memory

Repository source of truth for agent roles, current state, operating constraints and learning rules.

## Mandatory load order

1. `system/CHARTER.md` and `system/STATE.md` for shared rules and current project checkpoint.
2. The relevant role file: `research/AGENT.md` + `research/GOVERNANCE.md`, or `portfolio/AGENT.md` + `portfolio/DAILY_PROTOCOL.md`.
3. For portfolio work, read `portfolio/CURRENT_STATE.md` before historical decisions. Load a dated decision only when its rationale is relevant.
4. Read `interfaces/RESEARCH_TO_PORTFOLIO.md` for research handoffs.
5. Read `learning/LEARNING_SYSTEM.md`; load only relevant records from `/learning/research/`, `/learning/portfolio/` or `/learning/shared/`.

## Canonical ownership

- `system/STATE.md`: project-wide state and active checkpoint. No detailed portfolio ledger.
- `portfolio/CURRENT_STATE.md`: current owner-approved portfolio, model/test portfolio and active portfolio constraints.
- `portfolio/decisions/`: immutable dated allocation decisions and rationale.
- `research/`: Research Agent role, governance and research-specific state.
- `interfaces/`: cross-agent contracts.
- `learning/LEARNING_SYSTEM.md`: compact learning policy, evaluation criteria and attribution rules. Promote only stable behavioural conclusions into role memory, with links to evidence.
- `/learning/research/`, `/learning/portfolio/`, `/learning/shared/`: immutable evidence and dated learning records. These remain outside `llm_memory/` by design; see `learning/README.md` for the relationship.
- `docs/JOURNAL.md`: append-only project chronology with links, not a second memory store.
- `docs/` subdirectories: categorized technical documentation, methods and reports.

## Anti-duplication rules

1. Every fact has one canonical home. Other files link to it instead of copying it.
2. Current state is updated when a newer owner-approved decision supersedes it; historical decision records are never rewritten.
3. The journal records event, date, outcome and canonical link. It does not duplicate full decision rationale.
4. Do not load all historical documents by default. Start from this index and follow only relevant links.
5. ChatGPT account memory is a convenience, not a substitute for reading the current repository.
