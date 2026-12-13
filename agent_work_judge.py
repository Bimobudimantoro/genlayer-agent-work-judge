# v0.4.0
# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }

import json

import genlayer as gl
from genlayer.types import *


@gl.storage.allow
class Task:
    title: str
    criteria: str
    evidence_url: str
    status: str
    verdict: str
    reason: str


class AgentWorkJudge(gl.contract.Contract):
    """
    Adjudication primitive for the agentic economy.

    GenLayer is the judgment layer: contracts that need a decision, not just
    deterministic code. This contract applies that idea to agent and bounty
    work. A requester opens a task with written acceptance criteria. A worker
    submits public evidence, such as a GitHub repository, a deployed contract
    page, or a published article. Validators fetch the evidence, judge it
    against the criteria with their LLMs, and commit one verdict on-chain
    under the equivalence principle:

    - APPROVED: the evidence shows the criteria are met.
    - REJECTED: the evidence shows the criteria are not met.
    - NEEDS_REVIEW: the evidence is missing, unreachable, or too thin to judge.

    The verdict is the shared, enforceable outcome an escrow, bounty payout,
    or reputation update can be wired to, without trusting one backend, one
    oracle, or one AI model.
    """

    tasks: gl.storage.TreeMap[u256, Task]
    count: u256

    def __init__(self):
        self.count = u256(0)

    @gl.public.write
    def create_task(self, title: str, criteria: str) -> u256:
        task_id = self.count
        self.tasks[task_id] = Task(
            title=title[:200],
            criteria=criteria[:1000],
            evidence_url="",
            status="OPEN",
            verdict="",
            reason="",
        )
        self.count = task_id + u256(1)
        return task_id

    @gl.public.write
    def submit_evidence(self, task_id: u256, evidence_url: str) -> None:
        if not evidence_url.startswith("https://"):
            raise Exception("evidence_url must start with https://")
        task = self.tasks[task_id]
        task.evidence_url = evidence_url
        task.status = "SUBMITTED"
        self.tasks[task_id] = task

    @gl.public.write
    def judge(self, task_id: u256) -> str:
        task = self.tasks[task_id]
        if task.evidence_url == "":
            raise Exception("no evidence submitted for this task")
        title = task.title
        criteria = task.criteria
        evidence_url = task.evidence_url

        def evaluate() -> str:
            page = gl.nondet.web.render(evidence_url, mode="text")[:4000]
            prompt = f"""You are an impartial adjudicator for agent and bounty work.

TASK TITLE:
{title}

ACCEPTANCE CRITERIA:
{criteria}

EVIDENCE PAGE CONTENT:
{page}

Decide exactly one verdict:
- APPROVED: the evidence shows the acceptance criteria are met.
- REJECTED: the evidence shows the acceptance criteria are not met.
- NEEDS_REVIEW: the evidence is missing, unreachable, or too thin to judge.

Reply ONLY with valid JSON, no markdown, in this exact shape:
{{"verdict": "APPROVED", "reason": "one sentence grounded in the evidence, max 200 characters"}}
"""
            return gl.nondet.exec_prompt(prompt)

        raw = gl.eq_principle.prompt_comparative(
            evaluate,
            "Both outputs must give the same verdict category "
            "(APPROVED, REJECTED, or NEEDS_REVIEW) and their reasons must "
            "agree on the decisive evidence. Wording may differ.",
        )

        verdict = "NEEDS_REVIEW"
        reason = "Validator output could not be parsed as a verdict."
        start = raw.find("{")
        end = raw.rfind("}")
        if start >= 0 and end >= start:
            try:
                parsed = json.loads(raw[start : end + 1])
                candidate = str(parsed.get("verdict", "")).strip().upper()
                if candidate in ("APPROVED", "REJECTED", "NEEDS_REVIEW"):
                    verdict = candidate
                    reason = str(parsed.get("reason", "")).strip()[:200]
            except Exception:
                pass

        task.verdict = verdict
        task.reason = reason
        task.status = "JUDGED"
        self.tasks[task_id] = task
        return verdict

    @gl.public.view
    def get_task(self, task_id: u256) -> str:
        task = self.tasks[task_id]
        return json.dumps(
            {
                "title": task.title,
                "criteria": task.criteria,
                "evidence_url": task.evidence_url,
                "status": task.status,
                "verdict": task.verdict,
                "reason": task.reason,
            }
        )

    @gl.public.view
    def total_tasks(self) -> u256:
        return self.count
