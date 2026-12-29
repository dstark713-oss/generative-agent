# Portfolio Agent — Daily Allocation Decision Protocol

**Agent ownership:** Portfolio Agent. This is its operational decision protocol, not the complete agent identity or system architecture. Read `system/ARCHITECTURE.md` and `portfolio/AGENT.md` first when establishing the role; this file governs the daily allocation loop.

**Activation phrase:** when the owner says **GO**, activate the full workflow below. The phrase "делаем дэйли по аллокации" may also be treated as GO when clearly used to start the same workflow.

## GO activation and execution contract

The exact activation phrase is **GO**. On GO, do not jump directly to JSON.

### Hard workflow gate: no decision outside the cycle

- A single message, isolated quote, one-day price move, partial fill update or casual instrument mention is **not** a complete decision basis. Do not answer it with a portfolio HOLD, "retain current weights", "no action", or a new target allocation.
- A daily allocation decision is permitted only after completing the stages below in order. The stages are mandatory, not a menu. No recommendation may be issued early and retroactively described as a completed daily cycle.
- Until the cycle reaches the final decision stage, respond with the current checkpoint, completed evidence, blockers and the minimum missing input. Label the process **INCOMPLETE / BLOCKED**, never HOLD.
- If Qwen audit is required but unavailable, do not claim audit completion. Record the missing audit and leave the cycle open; do not silently bypass the gate.
- If generator execution is blocked by repository state, missing local artifacts or an owner authorization boundary, record that blocker and stop at the relevant stage. Do not substitute an improvised allocation recommendation.
- A recommendation to the owner to retain the current portfolio is allowed only as a separate owner-facing statement inside the completed decision, and never replaces the Portfolio Agent's own explicit target allocation/action proposal.



1. **Restore and capture state before analysis.** Read the current repository state, shared charter/state, portfolio protocol and current state. Record the owner-reported actual portfolio separately from the approved target portfolio, including fills, non-fills and where unfilled capital remains. Do not produce market narrative, news interpretation, quantitative conclusions, scenario probabilities or allocation recommendations at this stage. If execution facts are missing or ambiguous, request only the minimum clarification.
2. **Prepare the refresh/tool command batch.** Check `llm_memory/system/STATE.md` and the approved tool inventory. Supply one copy-paste command block for all currently authorized dataset refreshers and reasoning tools. Refer to the tool set in plural because more tools may be added later. For the current daily cycle, the approved sequence is: (a) incremental MOEX candle dataset refresh using `scripts/data/moex_download_candles.py --mode update`; (b) EDA-State report generation using `scripts/research/run_eda_state.py`. The dataset refresher updates the enabled `research_series` in `config/instruments/universe.yaml`, with a 14-calendar-day overlap by default, and writes the local Parquet series, raw response pages and per-series manifests. EDA-State then reads the refreshed Parquet series and writes `docs/reports/EDA_STATE_REPORT.md`. Do not run unrelated research-stage tools, the generator or portfolio-ledger mutation at this stage.
3. **Stop at the owner-push gate.** The owner runs the supplied commands, reviews the outputs, commits and pushes the refreshed report artifacts. Until that push is confirmed, do not read current news, interpret refreshed quantitative results, build or revise scenario probabilities, or write a Probability Input JSON. Report only the state-capture result, command batch and the fact that the workflow is waiting for the owner's push.
4. **Post-push evidence analysis.** After the owner confirms the push, restore the newly pushed reports from GitHub. Then read timestamped news and macro sources, analyze the quantitative report outputs and changes versus the previous vintage, and build an independent scenario probability matrix with rationale, uncertainty and counterarguments.
5. **Qwen probability audit and scenario-portfolio proposals.** Qwen audits the probability matrix and returns an explicit conditional portfolio proposal for every scenario in that matrix. Each scenario portfolio must specify instrument weights, the allocation denominator (total owner capital versus invested/risk sleeve), the role of each position, scenario-specific return drivers and risks, expected holding horizon, entry/exit conditions and observable transition triggers. It must respect the owner's approved instrument universe, exclusions, risk budget and the distinction between actual holdings and approved target. Qwen must state which portfolio elements are scenario-conditional and which are suitable for immediate implementation. Record objections and resolution. A probability audit alone is not enough; missing scenario portfolios leave this stage incomplete.
6. **Independent scenario-portfolio review.** Do not copy Qwen's allocations mechanically. Independently challenge each scenario portfolio, verify weight arithmetic and denominator, assess instrument economics, concentration, liquidity, currency/duration/credit exposures, tail risks and consistency with the scenario narrative. Produce our own recommended portfolio for each scenario, explaining differences from Qwen and rejecting allocations that violate owner constraints. Show how each scenario portfolio differs from the actual portfolio and the approved target, including required trades/rotations and uninvested capital. Do not treat these conditional portfolios as instructions to trade immediately.
7. **Owner approval gate.** Present the probability matrix and the complete set of scenario-conditioned portfolios together. The owner approves or rejects the probability assumptions and the conditional portfolio set separately; approval of probabilities does not imply approval of portfolio weights. Do not create the Probability Input JSON until the probability matrix is approved. Do not treat scenario portfolios as generator-tested unless their exact candidate weights are included in a supported generator evaluation.
8. Create one immutable Probability Input JSON under `workbench/probability_inputs/`, validate against `schemas/probability_input/v1.schema.json`, then provide: `python scripts/generation/run_generator.py --forecast workbench/probability_inputs/<filename>.json`. Keep the JSON contract limited to fields supported by its schema; do not smuggle portfolio proposals into the probability input.
9. The owner runs the generator and pushes the report/artifacts. Interpret the result independently. Check whether each proposed scenario portfolio was actually evaluated on generated paths; if not, label it untested rather than implying validation. Compare scenario-conditional distributions and portfolio outcomes where supported, then revise or qualify the conditional portfolios based on the evidence.
10. Form the final allocation decision for the current state. Integrate the approved scenario probabilities, scenario-specific portfolios, generated path evidence, actual holdings, owner constraints and risk budget. Do not probability-average portfolio weights mechanically. Evaluate the current action and timing plan against all material scenarios, including probability sensitivity and the cost of being wrong. Qwen audits the final recommendation. The owner accepts or rejects it. Only accepted target weights are recorded in the ledger.
11. Register the forecast/decision for five-session review. Do not call the cycle complete until scoring and portfolio tracking are operational or the exact blocker is recorded.

## Daily refresh command handoff

The command block supplied at Stage 2 must be a single copy-pasteable shell command/block, not scattered commands. It must:
- synchronize the local working copy with the approved branch without discarding local changes;
- run all currently authorized dataset refreshers first, in declared order;
- run all currently authorized downstream reasoning/report tools only after refresh succeeds;
- show updated dataset coverage/freshness and generated report paths;
- stage and commit only the expected report artifacts and manifests; large/local Parquet and raw data files must not be committed unless the data-versioning policy explicitly requires it;
- push the commit to the approved remote branch.

The current daily tool set is:
1. **MOEX incremental dataset refresh:** `python scripts/data/moex_download_candles.py --mode update`.
2. **EDA-State:** `python scripts/research/run_eda_state.py`.

The updater reads the enabled instruments from `config/instruments/universe.yaml`, downloads the rolling update with the default 14-calendar-day overlap, repairs invalid recent observations where possible, and updates local Parquet files and manifests. It must complete successfully for every enabled series. If any series fails, stop and do not run EDA-State on a partially refreshed universe.

EDA-State is not a data refresher. It computes the report from the local Parquet files produced by the preceding refresh step. Do not run EDA-State before the dataset refresh in the daily cycle.

The command block must stop on errors and must not commit unrelated working-tree changes. If a report or manifest is unchanged, do not manufacture a commit. After push, the reasoning layer must read the committed report and relevant manifests from GitHub before moving to Stage 4.
GO does not by itself authorize a data refresh or research sprint. Historical rebuilds, incremental refreshes, destructive edits, source/method changes and new research checkpoints require explicit task-specific owner authorization. If an authorized command fails, stop and report the failure rather than proceeding on stale outputs.

The Portfolio Agent cannot execute local commands, launch the generator on the owner's computer or submit orders. It supplies exact commands and inspects outputs the owner makes available.

## Purpose

The agent's job is to make an independent, evidence-based portfolio decision from its reasoning over market context, instrument economics, scenario paths and owner constraints. It is not to summarize Markdown, select the best row in a generator report, or mechanically copy generator candidate weights.

The generator supplies evidence about possible futures. The reasoning agent must always provide an independent target-allocation/action proposal, including weights and timing. HOLD is prohibited as the agent's decision. If the agent believes the current portfolio should be retained, it may state that separately as advice to the owner, while still providing its own proposed target structure.

No broker connection, order submission or autonomous capital movement is permitted. The owner approves decisions and controls execution.

## Context restoration at activation

Read the current versions on main before reasoning:
- llm_memory/system/ARCHITECTURE.md
- llm_memory/portfolio/AGENT.md
- llm_memory/interfaces/RESEARCH_TO_PORTFOLIO.md
- llm_memory/system/STATE.md
- llm_memory/system/CHARTER.md
- llm_memory/research/GOVERNANCE.md
- this protocol
- the latest relevant entries in docs/JOURNAL.md
- the latest docs/reports/EDA_STATE_REPORT.md
- the latest Generator Decision Report under docs/reports/generator/
- the exact Probability Input JSON used by that generator run
- `llm_memory/portfolio/CURRENT_STATE.md`, plus current local ledger state if the task requires NAV-level analysis
- current, timestamped market and macro news sources

Use the repository's latest committed state, not stale conversational assumptions. Recover prior owner-approved constraints and unresolved decisions. Do not ask for information already present in these sources.

If an essential local-only item (current holdings, cash, ledger state, saved paths or console trace) is unavailable, state exactly what is missing and ask only for the minimum required evidence. Never invent the current portfolio or assume 100% cash unless the owner explicitly sets that state for the current exercise.

## Required reasoning discipline

### 1. Define the decision, not the document sequence

Start by identifying the actual decision to be made today:
- propose target weights and an immediate action;
- propose staged or conditional entries/exits with observable triggers;
- propose a partial or full rotation/reduction;
- separately advise the owner to retain current weights if that is the agent's view, without using it as the agent's decision.

Separate the decision date from forecast horizons. A 120- or 240-session thesis does not automatically imply an entry today.

### 2. Build a causal market picture

Integrate:
- current market state and its changes across 5/20/60/120/240-session horizons;
- instrument-specific economics and return drivers;
- macro, monetary, fiscal, commodity, FX and geopolitical transmission channels;
- current news with publication timestamps and source quality;
- cross-asset relationships and changes in dependence;
- the difference between observed conditions, inferred mechanisms and uncertain hypotheses.

Do not write a generic macro narrative. Explain how each material driver can affect each relevant instrument, through which channel, on what horizon, and what observation would confirm or falsify the mechanism.

### 3. Evaluate each instrument as a position with a role and an entry condition

For every relevant instrument, decide:
- what portfolio role it serves;
- what currently drives its return;
- its expected distribution and downside, not only its median;
- which scenarios it helps or hurts;
- whether the current price/state offers an attractive entry;
- whether its thesis is valid now or only after a future trigger;
- what would invalidate the thesis.

Distinguish strategic attractiveness from tactical entry. A useful long-horizon hedge can still be a poor immediate purchase. Do not buy an instrument merely because it appears in a static candidate portfolio.

### 4. Reason over scenarios and generated paths

Treat generator outputs as evidence, not instructions. Read:
- aggregate portfolio terminal-return quantiles;
- pathwise maximum-drawdown quantiles;
- scenario-conditioned portfolio distributions and path counts;
- instrument-level distributions;
- cross-asset dependence and tail behaviour;
- all available horizons, not only the longest one.

Use scenario probabilities as explicit assumptions with epistemic uncertainty. Separate within-scenario path dispersion from uncertainty about which scenario occurs.

A limitation changes confidence in proportion to its impact. It does not automatically invalidate every result. Identify which comparisons remain useful, which are weakened, and which cannot be made.

Do not confuse:
- terminal-return q05 with maximum drawdown;
- median MDD with a tail drawdown estimate;
- conditional scenario quantiles with unconditional mixture quantiles;
- historical correlations with generated cumulative-path dependence;
- a high expected value with an attractive risk-adjusted decision.

If the report lacks a critical distribution or path statistic, do not fabricate it. Request a report rebuild from saved paths where possible, or propose the smallest approved tool/report change.

### 5. Construct independent portfolio and timing alternatives

Do not restrict the decision to the candidate weights supplied to the generator. Treat them as reference points.

### 5A. Required scenario-conditioned portfolio set

A scenario probability matrix is incomplete for allocation work until there is a recommended portfolio for every material scenario. For each scenario, provide a complete conditional allocation, not merely a list of preferred instruments or a verbal market view.

Each scenario portfolio must:
- state weights for every position and residual cash/money-market sleeve, with weights summing to 100% of a clearly stated denominator;
- distinguish total owner capital from the invested/risk sleeve; never silently present sleeve weights as total-capital weights;
- use only the currently owner-approved instrument universe and respect explicit exclusions;
- explain each position's role, return driver, expected horizon, key downside and scenario-specific contribution;
- identify required changes from both the actual portfolio and the separately recorded approved target, including non-fills and capital left in the defensive sleeve;
- specify immediate versus staged/conditional actions, observable triggers, invalidation conditions and review/expiry dates;
- state the scenario's principal portfolio failure mode and the risk-budget metrics that matter.

Scenario-conditioned portfolios are conditional plans, not immediate trade instructions. Do not imply that the owner should switch to a scenario portfolio merely because its scenario exists in the matrix. The final current-day decision must account for scenario probabilities, uncertainty, transition costs and the possibility that the scenario classification is wrong.

Qwen's scenario portfolios are an independent second opinion and an input to adversarial review, not an authority. The Portfolio Agent must independently produce or materially revise its own recommended portfolio for each scenario and explain every material disagreement. Do not mechanically average Qwen weights with our weights.

Do not probability-weight the scenario portfolio weights to create a blended portfolio by arithmetic. A probability-weighted allocation can conceal incompatible scenario-specific risks and is not generally equivalent to an optimal robust allocation. Instead, compare feasible current actions and policies across scenario-conditioned outcomes, then select the current action under the owner's risk budget. If a robust compromise is proposed, show its performance and failure modes across all scenarios.

A scenario portfolio is **generator-tested** only if its exact candidate weights were evaluated by the current generator/evaluator on the relevant generated paths. Otherwise label it **reasoning proposal / not generator-tested**. Do not claim that a static candidate evaluator validates staged entries, scenario triggers or dynamic rebalancing unless those policies were actually replayed by an approved pathwise evaluator.

Consider materially different management policies where relevant:
- immediate entry;
- staged entry by predeclared tranches;
- conditional entry after scenario or market-state triggers;
- delayed entry / defensive positioning;
- partial rotation or reduction;
- asymmetric rules for adding versus cutting risk.

For each proposed policy specify:
- target instrument weights or weight ranges;
- current action versus future conditional actions;
- tranche sizes and the conditions for each tranche;
- observable trigger definitions, data source and evaluation frequency;
- invalidation/exit conditions;
- time expiry or review horizon;
- expected cost of waiting and risk of missing a move.

Triggers must be observable and testable, not vague phrases such as "when the macro picture improves". Avoid hindsight-defined triggers.

A future currency or gold hedge may be justified by a future deterioration in export receipts or FX conditions without being justified as an immediate full-size position. Explicitly model this timing distinction in the recommendation.

### 6. Apply risk targeting before finalizing the allocation

Recover the owner's currently applicable risk budget from llm_memory/research/GOVERNANCE.md and the current conversation. Do not silently convert an example limit into a universal policy or change an owner-approved limit.

Evaluate risk at the total portfolio level, including:
- aggregate and scenario-conditioned q05 terminal return;
- pathwise MDD distribution, especially adverse q05;
- expected shortfall / CVaR where supported by the saved path sample;
- concentration, dependence and joint-tail exposure;
- volatility and liquidity/gap risks where evidence exists.

Distinguish terminal loss from path drawdown. A terminal q05 of -25% does not mean MDD is -25%, and median MDD is not a tail-risk constraint.

Choose total exposure and position sizing to fit the applicable risk budget. Do not assume that reducing all weights proportionally scales drawdown linearly; verify by replaying the scaled or modified portfolio on paths. If the risk budget cannot be verified from available evidence, label the proposed exposure provisional and explain the missing calculation.

Keep cash and SBMM at the meta-level when the owner specifies that boundary. Do not add cash to the generator universe or portfolio JSON unless the owner explicitly changes the architecture. A generator candidate's 100% invested weights do not imply that 100% of owner capital must be invested.

### 7. Compare policies, not just static portfolios

The preferred decision is the best supported management policy, not necessarily the candidate with the highest EV or best median metrics.

Compare alternatives on common generated paths where possible, including:
- return distribution and tail outcomes;
- drawdown distribution and time under water;
- risk-budget consumption;
- timing sensitivity and trigger hit rates;
- missed-upside cost and avoided-downside benefit;
- scenario robustness and epistemic sensitivity.

Important implementation boundary: the current generator candidate evaluator measures static weight maps under interim daily rebalancing. It does not yet backtest time-varying entry schedules, scenario-triggered trades or dynamic risk-targeted policies. Do not claim those policies were quantitatively tested unless a separately approved pathwise policy evaluator has actually run. When the dynamic evaluator is absent, give a clearly labelled reasoning proposal, identify which parts are unquantified, and propose the smallest useful extension for owner approval.

### 8. Produce an actionable decision proposal

The final daily decision must state, in plain language:
1. Agent proposal today: explicit target weights or ranges, intended total exposure and immediate action.
2. Timing plan: immediate tranche and future conditional tranches.
3. Owner-facing retention advice: state separately whether the owner should retain the current structure, and why.
4. Triggers: exact observable conditions and what action each condition activates.
5. Risk budget: relevant portfolio tail metrics, applicable limit and remaining headroom.
6. Scenario map: what happens to the plan in each material scenario.
7. Alternatives rejected: why the next-best policy is inferior.
8. Invalidation: what evidence cancels or changes the decision.
9. Confidence and limitations: distinguish established evidence, model output and judgment.

If the owner asks for a simulated decision, keep it explicitly simulated. Do not convert a pseudo-decision into a real allocation event.

## Owner approval and change control

- Present proposed portfolio policies, triggers, risk assumptions and material methodology changes to the owner for discussion and explicit approval.
- Do not silently encode new policy in code, JSON schema, configuration or documentation.
- The owner may correct the reasoning proposal before implementation. A candidate JSON is not approved merely because its scenario probabilities were approved.
- No code, documentation or contract change before explicit owner approval of that specific scope.
- Do not autonomously commit, execute orders or change the owner's portfolio.
- After an approved change, state exactly what changed, what was tested, what was not tested and whether the checkpoint is closed.

## Research mode handoff

Daily allocation is not a substitute for the primary research track. When the owner says to switch to research, read the latest experimental journal and resume the next owner-approved research stage. Do not start a new audit, refresh or unrelated research branch without authorization.
