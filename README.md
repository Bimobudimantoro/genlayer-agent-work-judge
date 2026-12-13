# Agent Work Judge

A standalone GenLayer Intelligent Contract for adjudicating agent and bounty
work, built on what GenLayer actually is: the adjudication layer for the
agentic economy. GenLayer contracts do not just run deterministic code, they
reach consensus on judgment. Validators read public evidence, apply written
criteria with their LLMs, and commit one shared verdict on-chain.

## How it works

1. `create_task(title, criteria)` opens a task with written acceptance
   criteria.
2. `submit_evidence(task_id, evidence_url)` attaches public evidence, such
   as a GitHub repository, a deployed contract page, or a published article.
3. `judge(task_id)` fetches the evidence with `gl.nondet.web.render`, asks
   the validators' LLMs to judge it against the criteria, and stores one
   verdict under `gl.eq_principle.prompt_comparative`:
   - `APPROVED`: the evidence shows the criteria are met.
   - `REJECTED`: the evidence shows the criteria are not met.
   - `NEEDS_REVIEW`: the evidence is missing or too thin to judge.
4. `get_task(task_id)` and `total_tasks()` expose the shared outcome that an
   escrow release, bounty payout, or reputation update can be wired to.

## Why GenLayer

A normal smart contract cannot read a repository and decide whether the work
meets a specification. A single AI backend can, but the counterparty has to
trust that backend. GenLayer removes that trust: a leader proposes the
verdict, independent validators verify it against the same evidence and
criteria, and the accepted result becomes shared on-chain state with an
appeal path. That is the judgment layer agent-to-agent commerce needs when a
task is ambiguous, incomplete, or contested.

## Contract

- File: `agent_work_judge.py`
- GenVM: v0.4.0, runner `py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0`
- Constructor: no arguments
- Write: `create_task`, `submit_evidence`, `judge`
- View: `get_task`, `total_tasks`

## Checks done before deployment

- Python syntax compile: passed.
- `genvm-lint lint`: passed (3 checks).
- A first live call on Studio Next exposed that `prompt_comparative` takes
  its principle as a positional-only argument in this SDK; the contract
  passes it positionally.
