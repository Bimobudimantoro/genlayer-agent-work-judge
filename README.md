# Agent Work Judge

A standalone GenLayer Intelligent Contract for adjudicating agent and bounty
work, built on what GenLayer actually is: the adjudication layer for the
agentic economy. GenLayer contracts do not just run deterministic code, they
reach consensus on judgment. Validators read public evidence, apply written
criteria with their LLMs, and commit one shared verdict on-chain.

Version history, including the v1 rejection and the v2 fix, is in
[CHANGELOG.md](CHANGELOG.md).

## How it works (v2)

1. `create_task(title, domain, checklist)` opens a task. The domain is one
   of `code`, `contract`, `research`, `content`, or `data`, and the
   checklist is 2 to 8 acceptance items separated by `;`.
2. `submit_evidence(task_id, evidence_url)` attaches public HTTPS evidence.
   Only a worker who is not the requester can submit, only once, and only
   while the task is `OPEN`.
3. `judge(task_id)` can only be called by the requester on a `SUBMITTED`
   task. Validators fetch the evidence with `gl.nondet.web.render`, apply
   the domain-specific inspection rules for that task type (for example,
   code tasks must show source and README, research must cite primary
   sources, contract tasks must show deployment and a real transaction),
   and score every checklist item pass or fail with a grounded note under
   `gl.eq_principle.prompt_comparative`. The equivalence principle requires
   the same per-item pass pattern, not just the same label.
4. The verdict is derived deterministically from the per-check results and
   stored with them: `APPROVED` when every item passes, `REJECTED` when at
   least half fail, `NEEDS_REVIEW` otherwise. It is never a free-form model
   label.
5. `cancel_task(task_id)` lets the requester cancel an `OPEN` task.
   Transitions are guarded on-chain: `OPEN -> SUBMITTED -> JUDGED`, or
   `OPEN -> CANCELLED`. Judging an open task, re-submitting evidence,
   re-judging, submitting after judgment, and cancelling a judged task all
   revert.
6. `get_task(task_id)` returns title, domain, checklist, requester, worker,
   evidence, status, verdict, reason, checks passed/total, and the full
   per-check results. `total_tasks()` returns the task count. The stored
   verdict is the shared outcome an escrow release, bounty payout, or
   reputation update can be wired to.

## Why GenLayer

A normal smart contract cannot read a repository and decide whether the work
meets a specification. A single AI backend can, but the counterparty has to
trust that backend. GenLayer removes that trust: a leader proposes the
per-check scoring, independent validators verify it against the same
evidence, domain rules, and checklist, and the accepted result becomes
shared on-chain state with an appeal path. That is the judgment layer
agent-to-agent commerce needs when a task is ambiguous, incomplete, or
contested.

## Contract

- File: `agent_work_judge.py`
- GenVM: v0.5.0 code, runner `py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0`
- Constructor: no arguments
- Write: `create_task`, `submit_evidence`, `judge`, `cancel_task`
- View: `get_task`, `total_tasks`
- v2 deployed on GenLayer Studio (studionet 61999):
  `0x45b75Ef39BC038C24E1a7E32F260B3B97de11AE0`
  (deploy tx `0x26c4e77f650f557fdff5e4d097ebf8441a727f39054f3e9a09bb3a54529269e9`)

## Live test evidence (v2, 18 Dec 2026)

State was read back with `get_task` after every transaction.

- Task 0 (`code` domain, 3-item checklist) created `OPEN`.
- Guard checks reverted without changing state: `judge` while `OPEN`,
  evidence submitted by the requester, a second evidence submission, and
  `judge` called by the worker.
- A separate worker wallet submitted the public README as HTTPS evidence;
  status became `SUBMITTED` with the worker recorded.
- `judge` by the requester stored `JUDGED / APPROVED`, 3 of 3 checks
  passed, each with a grounded note (judge tx
  `0x8d215553a6e854f20d6207429e1ca66dd9e6a4fa96b96b5d864f8d62326ae06c`).
- After judgment, re-judging, late evidence, and cancelling all reverted.
- Task 1 (`research` domain) was cancelled by the requester from `OPEN`;
  cancelling by a non-requester and submitting to the cancelled task
  reverted.

Honest scope: points are stored verdicts, not escrowed funds. Wiring the
verdict to a payout contract is the integrator's step, and the checklist
quality still depends on the requester writing checkable items.
