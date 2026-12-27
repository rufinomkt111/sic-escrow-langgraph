"""Deterministic two-agent flow with a poster-side total guard."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


class SicClient(Protocol):
    def quote_task(self, spec: dict) -> dict: ...
    def post_task(self, spec: dict, amount_usdc: str) -> dict: ...
    def claim_task(self, task_id: int) -> dict: ...
    def submit_result(self, task_id: int, result: str) -> dict: ...
    def accept_task(self, task_id: int) -> dict: ...


@dataclass(frozen=True)
class FlowResult:
    accepted: bool
    reason: str
    task_id: int | None = None


def total_is_correct(worker_total_usdc: str, expected_total_usdc: str) -> bool:
    """Compare decimal USDC strings without floating point."""
    return worker_total_usdc.strip() == expected_total_usdc.strip()


def run_two_agent_flow(
    client: SicClient,
    spec: dict,
    result: str,
    worker_total_usdc: str,
    expected_total_usdc: str,
) -> FlowResult:
    """Post -> claim -> submit -> guard -> accept.

    The poster recomputes the total from its own spec before accepting. A wrong
    total returns before any accept call, so no payment can occur.
    """
    quote = client.quote_task(spec)
    posted = client.post_task(spec, quote["amount_usdc"])
    task_id = int(posted["task_id"])
    client.claim_task(task_id)
    client.submit_result(task_id, result)
    if not total_is_correct(worker_total_usdc, expected_total_usdc):
        return FlowResult(False, "wrong total rejected before accept", task_id)
    client.accept_task(task_id)
    return FlowResult(True, "accepted and paid", task_id)
