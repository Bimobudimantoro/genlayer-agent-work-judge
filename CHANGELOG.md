# Changelog

## v2, 18 Dec 2026 (contract code v0.5.0)

Correct-and-retry after the v1 Builder rejection. Steward reason, verbatim:
"Call judge after attaching an HTTPS evidence URL. The contract compares
and stores a model label without domain-specific checks or guards on task
transitions."

What changed:

- Domain-specific checks: tasks carry a domain (`code`, `contract`,
  `research`, `content`, `data`) and a structured checklist of 2 to 8
  acceptance items. Judging injects inspection rules for that domain into
  the validator prompt, and validators score every checklist item pass or
  fail with a grounded note. The equivalence principle requires the same
  per-item pass pattern.
- No more model label: the verdict is derived deterministically from the
  per-check results (`APPROVED` all pass, `REJECTED` at least half fail,
  `NEEDS_REVIEW` otherwise) and stored together with the full per-check
  results, checks passed, and checks total.
- Transition guards: `OPEN -> SUBMITTED -> JUDGED`, or `OPEN -> CANCELLED`
  by the requester. Evidence is accepted once, only while `OPEN`, only
  from a worker who is not the requester. Only the requester can call
  `judge`, only on a `SUBMITTED` task. Illegal transitions revert.
- Storage dataclass constructor kept correct (`@gl.storage.allow` plus
  `@dataclass`, positional construction).

Deployment and live test (GenLayer Studio, studionet 61999):

- Contract: `0x45b75Ef39BC038C24E1a7E32F260B3B97de11AE0`
- Deploy tx: `0x26c4e77f650f557fdff5e4d097ebf8441a727f39054f3e9a09bb3a54529269e9`
- Task 0, `code` domain, 3-item checklist, evidence the public README:
  `JUDGED / APPROVED`, 3 of 3 checks passed with notes, read back via
  `get_task`. Judge tx:
  `0x8d215553a6e854f20d6207429e1ca66dd9e6a4fa96b96b5d864f8d62326ae06c`
- Guards verified by state readback after each attempt: judge while
  `OPEN`, requester self-submission, second submission, worker calling
  judge, re-judging, late evidence, and cancelling a judged task all
  reverted without changing state.
- Task 1, `research` domain: cancelled by the requester from `OPEN`;
  non-requester cancel and submission to the cancelled task reverted.

## v1, 13 Dec 2026 (contract code v0.4.0)

First Builder submission (Intelligent Contracts), rejected on review.

- Contract: `0xaf3816028eEf12c303102B936887B8D93A03F035`
- Deploy tx: `0x7d2e2faf1f32ccfd5489838ce0e2b39a532cf5eb62ae5a1274c23cf3dafdd3d2`
- Design: `create_task(title, criteria)`, `submit_evidence`, `judge`
  storing one verdict (`APPROVED`, `REJECTED`, `NEEDS_REVIEW`) from
  validator consensus over the evidence page.
- Known limitations found in review: the stored verdict was a model label
  without domain-specific checks, and task transitions had no guards
  (evidence could be overwritten, judging was not restricted by status or
  caller). The deployed instance also predated the storage dataclass
  constructor fix that was already in the repo code. Fixed in v2 above.
