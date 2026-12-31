# Changelog

## v4, 31 Dec 2026 (contract code v0.7.0)

Correct-and-retry after the v3 Builder rejection. Steward reason, in
substance: on a submitted two-item task, one validator output used
[false, false] and the other ["false", "false"] in the pass fields. Both
express two failures under the comparison rule, but the Boolean output
finalized REJECTED at 0/2 and the string output finalized APPROVED at
2/2. Require JSON Booleans in every pass field before comparison, then
tally the validated values without coercion.

Root cause: `bool(entry.get("pass", False))`, and `bool("false")` is True
in Python.

What changed:

- `strict_bool()` validates every pass field: only a real JSON boolean
  counts. Strings ("true"/"false"), numbers, null, or a missing field
  count as failed, never coerced to a pass. The tally counts validated
  booleans only.
- The equivalence principle now states every check value must be a JSON
  boolean true or false, the strings 'true' and 'false' are not
  booleans, an output using them is invalid and NOT equivalent to a
  boolean output, and an invalid pattern must never approve. The judge
  prompt says the same.
- The v3 boundary fix is untouched: eight 200-character items still store
  the full joined checklist at exactly 1,614 characters.
- Parser unit test before deploy: [false,false] and ["false","false"]
  both tally 0 (REJECTED), [true,true] tallies 2 (APPROVED),
  ["true","true"] tallies 0 (REJECTED).

Deployment and live test (GenLayer Studio, studionet 61999), state read
back after every transaction:

- Contract: `0x9D67f86F2F07dC80B62F40E58bcd82FD071471da`
- Deploy tx: `0xbb9fa22ac5c3465cb06cfbe3e721e9e53805b2632db205c483c9b541215e990e`
- Task 3, the steward scenario shape, two checklist items requiring exact
  phrases absent from the evidence: JUDGED REJECTED, 0/2. Judge tx
  `0xe2f443514f854517b8c607d72333b19adc51bcef8c47f80f46d67734534ebe19`.
- Task 0, one phrase present and one absent: JUDGED REJECTED, 1/2.
  Judge tx `0x67cdd4ccb2e850b3d89a306fd8f5788102c9b97324b8ff0f63329138bd63319f`.
- Task 1, APPROVED regression against this README: JUDGED APPROVED, 2/2.
  Judge tx `0xe5b012fde03e25419ba8bd03ea7aece398e8ceeeb9c36767d95a9ca2d59fbaaa`.
- Task 2, boundary regression, eight 200-character items: stored
  checklist read back at exactly 1,614 characters, JUDGED NEEDS_REVIEW
  7/8 with the decisive suffix item failing. Judge tx
  `0x1a5e6ae3e1d9d561ea28cfd0efa31f9057384d02aa23e9ec35527bbee61777ec`.

Honest limit: validators cannot be forced to emit string-typed pass
fields on demand, so the string-output half of the steward scenario is
proven by the parser unit test and the equivalence text, while the live
test proves the failing two-item task finalizes REJECTED 0/2 on the new
contract.

## v3, 27 Dec 2026 (contract code v0.6.0)

Correct-and-retry after the v2 Builder rejection. Steward reason, verbatim:
"Create a task with eight 200-character checklist items. All pass
validation, but joining them adds 14 separator characters before storage
clips the text. Both validators can agree to APPROVED on the shortened
checklist even when the evidence fails a requirement in the discarded
suffix. Store the full joined checklist after validating individual item
lengths."

What changed:

- Full checklist storage: `create_task` validates each item individually
  (2 to 8 items, 10 to 200 characters) and stores the full joined
  checklist with no clipping. It is bounded by construction at 1,614
  characters (8x200 plus 7 separators). v2 stored `join(items)[:1600]`,
  silently discarding the last 14 characters of item 8.
- Title bound-reject: titles over 200 characters are rejected at
  creation. v2 silently clipped the title that feeds the judging prompt.
- Full per-check results: the complete `checks_result` JSON is stored,
  bounded by construction. v2 clipped it at 3,000 characters, which
  could cut the JSON mid-string and hide the last item's result.
- Kept and disclosed: evidence page text is read up to 6,000 characters
  in the judging prompt (fail-safe, a requirement met only past that
  point fails), validator notes capped at 120 and summary at 200
  characters as instructed in the prompt. Neither can create a false
  `APPROVED`. Evidence URLs were already bound-rejected over 500 chars.

Deployment and live test (GenLayer Studio, studionet 61999):

- Contract: `0x516bCC1b612a6644c228925D986Df6668Ed32065`
- Deploy tx: `0x2e593cace9f30883a528c7dd685dfdb49c4f2bbd4bac3abbf9d69a2c05f8e283`
  (one earlier deploy attempt failed `invalid_contract runner malformed`
  because a comment pushed the Depends header off line 2, fixed before
  this deploy)
- Task 0, steward scenario: eight items of exactly 200 characters,
  joined checklist 1,614 characters, item 8 requiring the exact phrase
  `ZEBRA-QUANTUM-HARBOR-7741` in its final suffix. Stored checklist read
  back full length with item 8 intact. Separate worker submitted the
  public README. Judged `NEEDS_REVIEW`, 6 of 8 passed, item 8 failed
  because the phrase is absent, stored `checks_result` valid JSON of
  2,860 characters with all 8 entries. Judge tx:
  `0xee6f75f6646ea72a48d8315cdff386afc8e5a1243e6961e939b449390192c2f7`
  (first judge tx decided without applying state, readback caught it,
  rerun applied).
- Guards verified by readback: judge while `OPEN` and second evidence
  submission reverted without changing state.
- Task 2 regression (`content`, 2 items): `JUDGED / APPROVED`, 2 of 2.
- Task 1 (`code`, 2 items): `JUDGED / REJECTED`, 1 of 2, raw README
  shows no repository listing. Total tasks 3.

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
