# Collaboration Calibration Log — 2026-12-29

## Episode

Owner request to make the assistant's working style adapt across research and portfolio sprints, while keeping shared project learning separate from assistant-specific operating memory.

## Durable shared lessons

1. **Cross-model review is a calibration instrument, not a vote.** When several LLMs or data sources inspect the same system, preserve each source's scope and evidence. Resolve disagreements against primary artifacts, code invariants and reproducible tests. Do not equate confidence, recency or majority with correctness.
2. **Independent review must precede owner-led debugging.** The assistant should derive expected invariants and inspect the implementation before relying on the owner to identify obvious defects.
3. **Separate source roles and epistemic status.** A reviewer can identify a defect but may not have executed the code; a generated report can look plausible while violating an invariant; a correct implementation does not validate the model. Record these distinctions explicitly.
4. **Learning should be selective.** Persist repeated failure modes, consequential corrections, durable operating rules and decisions that change future behavior. Do not turn the log into a transcript or record every conversational detail.
5. **Adaptation is measured behaviorally.** Useful signals are fewer repeated category errors, more independent checks, tighter scope control, better attribution and explicit closure. Context accumulation alone is not proof of learning.

## Role-local versus shared memory

- Shared principles belong in this log and llm_memory/learning/LEARNING_SYSTEM.md.
- Owner-specific collaboration preferences and assistant self-corrections belong in llm_memory/assistant/WORKING_MODEL.md; they should not silently become universal rules for the Research or Portfolio Agent.
- Research methods, portfolio decisions and forecast outcomes remain in their existing domain-specific learning paths.

## Owner direction

The owner explicitly asked the assistant to adapt to a long-running, research-lab style of collaboration, to learn from multi-LLM and multi-source episodes, and not to run background monitoring. The assistant should work only when prompted and stop when interrupted.

## Verification

This entry records a process-calibration episode, not a research result. No model performance, test pass or project-stage change is claimed.
