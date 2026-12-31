# Agent Work Judge

A standalone GenLayer Intelligent Contract for adjudicating agent and bounty
work, built on what GenLayer actually is: the adjudication layer for the
agentic economy. GenLayer contracts do not just run deterministic code, they
reach consensus on judgment. Validators read public evidence, apply written
criteria with their LLMs, and commit one shared verdict on-chain.

Version history, including the v1, v2 and v3 rejections and the v4 fix, is in
[CHANGELOG.md](CHANGELOG.md).

## How it works (v4)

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
   the same per-item pass pattern, not just the same label. Every pass value must be a JSON boolean: the strings "true" and "false" are invalid, never coerced (bool("false") is True in Python), and an output using them is not equivalent to a boolean output and must never approve. Only validated booleans are tallied.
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
- GenVM: v0.6.0 code, runner `py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0`
- Constructor: no arguments
- Write: `create_task`, `submit_evidence`, `judge`, `cancel_task`
- View: `get_task`, `total_tasks`
- v3 deployed on GenLayer Studio (studionet 61999):
  `0x516bCC1b612a6644c228925D986Df6668Ed32065`
  (deploy tx `0x2e593cace9f30883a528c7dd685dfdb49c4f2bbd4bac3abbf9d69a2c05f8e283`)
- v2 was `0x45b75Ef39BC038C24E1a7E32F260B3B97de11AE0` (rejected, see
  CHANGELOG v3)

## Live test evidence (v3, 27 Dec 2026)

State was read back with `get_task` after every transaction. Contract
`0x516bCC1b612a6644c228925D986Df6668Ed32065`, total tasks 3.

- Steward scenario, task 0 (`code` domain): eight checklist items of
  exactly 200 characters each, joined checklist 1,614 characters. Item 8
  requires the exact phrase `ZEBRA-QUANTUM-HARBOR-7741` in its final
  suffix, the part v2 storage clipping discarded. Stored checklist read
  back at full 1,614 characters with item 8 intact, `checks_total` 8.
- Guards reverted without changing state: `judge` while `OPEN`, and a
  second evidence submission after `SUBMITTED`.
- A separate worker submitted the public README as evidence. Judging
  stored `JUDGED / NEEDS_REVIEW`, 6 of 8 checks passed. Item 8 failed
  with the note that the required phrase does not appear in the page, so
  the full checklist was scored and no false `APPROVED` was possible.
  Stored `checks_result` is valid JSON, 2,860 characters, 8 entries,
  item 8 result present. Judge tx (rerun, first judge tx decided without
  applying state, readback caught it):
  `0xee6f75f6646ea72a48d8315cdff386afc8e5a1243e6961e939b449390192c2f7`.
- Regression, task 2 (`content` domain, 2 items about the README
  itself): `JUDGED / APPROVED`, 2 of 2 checks passed.
- Task 1 (`code` domain) judged `REJECTED`, 1 of 2: the raw README does
  not show a repository listing, which the validators correctly failed.

No silent clipping remains where it can change a verdict: the full
joined checklist is stored (bounded by construction at 1,614 chars),
titles over 200 characters are rejected at creation instead of clipped,
and the full per-check JSON is stored. Disclosed prompt bounds that
cannot create a false approval: evidence page text is read up to 6,000
characters (a requirement met only past that point fails safe), and
validator notes and summary are capped at 120 and 200 characters as
instructed in the prompt.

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
