# sic-escrow-langgraph

Early work for the P1 bounty **Public integration of sic-escrow-mcp with a popular agent framework** (siccfo/sic-escrow #111).

Framework: **LangGraph (Python)**. Two independent agents (poster and worker), each with its own signer scope, wrapping the published `sic-escrow-mcp` npm/SDK over stdio. The core flow is deterministic and needs no LLM API key; an optional model-assisted result description is a later extension.

Safety model:

- Read-only by default. Write tools are created only when writes are explicitly enabled.
- Base mainnet is refused unless `SIC_MAINNET=true` is set explicitly.
- Private keys are never printed; logs and errors receive redacted placeholders.
- Placeholder keys only in documentation; a dedicated wallet with a small balance is required for any live run.
- Per-task spend cap enforced before any signing call.

Status: package skeleton, safety gates and unit tests are in this repo. The one-command local Anvil demo (post -> claim/accept -> submit -> accept -> payment with mock USDC) and the negative wrong-total test are the next milestones before assignment. No on-chain claim, mainnet deployment or fund movement has been made.

Bounty: https://github.com/siccfo/sic-escrow/issues/111
