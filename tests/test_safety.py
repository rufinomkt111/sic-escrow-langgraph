"""Safety and total-guard tests (no network, no keys)."""

import pytest

from sic_escrow_langgraph.graph import run_two_agent_flow
from sic_escrow_langgraph.safety import (
    SafetyError,
    SicConfig,
    assert_mainnet_allowed,
    assert_write_allowed,
    config_from_env,
    redact_secret,
)


class FakeClient:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def quote_task(self, spec):
        self.calls.append("quote")
        return {"amount_usdc": "1.000000"}

    def post_task(self, spec, amount_usdc):
        self.calls.append("post")
        return {"task_id": 1}

    def claim_task(self, task_id):
        self.calls.append("claim")

    def submit_result(self, task_id, result):
        self.calls.append("submit")

    def accept_task(self, task_id):
        self.calls.append("accept")


def test_readonly_default_rejects_writes():
    cfg = SicConfig(
        rpc_url="https://mainnet.base.org",
        escrow_address="0x6a156bb17046cb941b79ac7691b242163f98a472",
        usdc_address="0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
    )
    with pytest.raises(SafetyError):
        assert_write_allowed(cfg)


def test_base_mainnet_refused_without_explicit_flag():
    cfg = SicConfig(
        rpc_url="https://mainnet.base.org",
        escrow_address="0x6a156bb17046cb941b79ac7691b242163f98a472",
        usdc_address="0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
        allow_writes=True,
        mainnet_enabled=False,
    )
    with pytest.raises(SafetyError):
        assert_mainnet_allowed(cfg, 8453)


def test_env_defaults_to_read_only():
    cfg = config_from_env({
        "SIC_RPC_URL": "https://mainnet.base.org",
        "SIC_ESCROW_ADDRESS": "0x6a156bb17046cb941b79ac7691b242163f98a472",
        "SIC_USDC_ADDRESS": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
    })
    assert cfg.allow_writes is False
    assert cfg.mainnet_enabled is False


def test_wrong_total_never_accepts():
    client = FakeClient()
    out = run_two_agent_flow(
        client,
        {"kind": "csv-summary"},
        "done",
        worker_total_usdc="1.000001",
        expected_total_usdc="1.000000",
    )
    assert out.accepted is False
    assert "accept" not in client.calls
    assert "submit" in client.calls


def test_correct_total_accepts():
    client = FakeClient()
    out = run_two_agent_flow(
        client,
        {"kind": "csv-summary"},
        "done",
        worker_total_usdc="1.000000",
        expected_total_usdc="1.000000",
    )
    assert out.accepted is True
    assert client.calls[-1] == "accept"


def test_secret_redaction():
    assert redact_secret("0x" + "ab" * 32) == "<redacted:66 chars>"
