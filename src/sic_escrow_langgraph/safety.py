"""Fail-closed safety gates for the SIC escrow integration.

The MCP server is authoritative for chain and writes; this module adds a local
guard so a misconfigured client cannot turn on writes or Base mainnet by accident.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Mapping

BASE_MAINNET_CHAIN_ID = 8453


class SafetyError(RuntimeError):
    """Raised when a configuration would violate the integration safety model."""


@dataclass(frozen=True)
class SicConfig:
    rpc_url: str
    escrow_address: str
    usdc_address: str
    allow_writes: bool = False
    mainnet_enabled: bool = False
    max_task_usdc: int = 5

    def __post_init__(self) -> None:
        if self.max_task_usdc <= 0:
            raise SafetyError("max_task_usdc must be positive")


_TRUE = {"1", "true", "yes", "on"}


def _flag(value: str | None) -> bool:
    return (value or "").strip().lower() in _TRUE


def config_from_env(environ: Mapping[str, str] | None = None) -> SicConfig:
    env = os.environ if environ is None else environ
    try:
        return SicConfig(
            rpc_url=env["SIC_RPC_URL"],
            escrow_address=env["SIC_ESCROW_ADDRESS"],
            usdc_address=env["SIC_USDC_ADDRESS"],
            allow_writes=_flag(env.get("SIC_MCP_ALLOW_WRITES")),
            mainnet_enabled=_flag(env.get("SIC_MAINNET")),
            max_task_usdc=int(env.get("SIC_MCP_MAX_TASK_USDC", "5")),
        )
    except KeyError as exc:
        raise SafetyError(f"missing required env var: {exc.args[0]}") from exc


def assert_write_allowed(config: SicConfig) -> None:
    if not config.allow_writes:
        raise SafetyError("writes disabled: set SIC_MCP_ALLOW_WRITES=true explicitly")


def assert_mainnet_allowed(config: SicConfig, chain_id: int) -> None:
    if chain_id == BASE_MAINNET_CHAIN_ID and not config.mainnet_enabled:
        raise SafetyError("Base mainnet refused: set SIC_MAINNET=true explicitly")


def redact_secret(value: str | None) -> str:
    """Never return key material; logs and errors receive this instead."""
    if not value:
        return ""
    return f"<redacted:{len(value)} chars>"
