# YieldLock MCP Submission Package

## 1. Track breakdown

### What the track asks for explicitly

- Lido-native agent tooling for `stETH` and `wstETH`
- support for stake, unstake, wrap, unwrap, and rewards queries
- governance actions and `dry_run`
- bonus value from treasury primitives and vault monitoring

### What the track is implicitly rewarding

- infrastructure other agents can plug into immediately
- safety rails that make autonomous actions credible
- a demo that makes capital protection obvious in under 90 seconds

### What judges will find impressive

- a real MCP server, not a fake “tool list” inside a dashboard
- a contract-level invariant proving the agent cannot touch principal
- one coherent product that plausibly covers all three Lido bounty asks

## 2. Winning idea

**YieldLock MCP**

The reference MCP server for Lido positions, paired with a principal-protected `wstETH` treasury so agents can fund themselves from staking yield while monitoring Lido Earn drift and staging governance actions from the same interface.

## 3. Product definition

### One-line concept

An AI-native treasury operating system for Lido where agents can manage positions safely because principal is locked and every action goes through `dry_run`.

### Problem it solves

Agents can already propose trades, but treasury teams still do not trust them with capital. YieldLock fixes that by giving agents native Lido actions, a safety-first treasury primitive, and a visible audit trail.

### Why it wins this track

This is the cleanest way to make the sponsor feel understood. The MCP server is the main artifact, the treasury contract proves safety, and the vault monitor turns the system into something that feels operational on day one.

## 4. MVP scope

### User flow

1. Treasury deposits `wstETH` into `YieldOnlyTreasury`.
2. Agent queries rewards and runs `dry_run`.
3. Agent spends only unlocked yield to fund its ops wallet.
4. Agent monitors Lido Earn vaults and emits a plain-language alert.
5. Agent prepares or queues a governance action through the same MCP surface.

### Core features

- MCP tools for `stake`, `unstake`, `wrap`, `unwrap`, `query_rewards`, `monitor_vaults`, `governance_vote`, and `dry_run`
- principal-protected treasury primitive
- deterministic vault monitor with benchmark comparison and allocation drift
- single-screen demo dashboard

### Real vs simulated

**Real**

- Treasury math and invariant enforcement
- MCP tool registry and dry-run semantics
- Plain-language alert generation
- Solidity treasury contract source

**Simulated**

- Live onchain execution
- Live APYs and benchmark feeds
- Governance submission hashes

## 5. Architecture

### Frontend

- Production target: Next.js + Tailwind single-screen operator console
- Hackathon MVP: static SPA served locally without Node for a guaranteed demo

### Backend

- Production target: FastAPI with MCP gateway, policy engine, and data adapters
- Hackathon MVP: zero-dependency Python HTTP server plus a real stdio MCP server entrypoint

### Integrations

- Lido stake and wrap lifecycle
- withdrawal queue requests
- Lido Earn vault monitor adapter
- governance action formatter
- treasury policy engine

## 6. Code structure

- `lido_hackathon/server.py` local HTTP server
- `lido_hackathon/mcp_server.py` stdio MCP server
- `lido_hackathon/engine.py` treasury, dry-run, governance, and monitor logic
- `lido_hackathon/data.py` strategy, pitch copy, and source metadata
- `lido_hackathon/contracts/YieldOnlyTreasury.sol` contract primitive
- `lido_hackathon/static/index.html` frontend shell
- `lido_hackathon/static/app.js` client rendering
- `lido_hackathon/static/styles.css` visual system
- `lido_hackathon/test_engine.py` unit tests

## 7. Demo flow

### What happens in 60 seconds

1. Show that the treasury has `250 wstETH`, but only unlocked yield is spendable.
2. Click `Run Winning Demo`.
3. The first step is `dry_run`, proving the agent never writes blind.
4. The payout sends only `2.4 wstETH` of yield to the ops wallet.
5. The monitor flags DVV drift in plain English.
6. The same MCP interface queues a governance action.

### What makes it memorable

- One interface covers all three bounty asks
- The principal safety invariant is instantly legible
- The demo ends with a governance action, so it feels complete

## 8. Submission content

### Project description

YieldLock MCP is a Lido-native Agent Treasury OS. It gives AI agents a reference MCP server for staking, wrapping, unwrapping, unstaking, rewards queries, vault monitoring, and governance actions. Treasury capital sits inside a principal-protected `wstETH` contract that only releases unlocked staking yield, so the agent can pay for operations without ever touching principal.

### One-line pitch

The reference MCP server for Lido positions, with a treasury contract that lets agents spend yield but never principal.

### 60-second pitch

Most agent demos can move money, but they still look unsafe. YieldLock MCP changes that for Lido. We built the reference MCP server for `stETH` and `wstETH`, including stake, unstake, wrap, unwrap, rewards, vault monitoring, governance actions, and `dry_run`. On top of that, we added a principal-protected treasury contract where the agent can only spend unlocked `wstETH` yield. In the demo, the agent dry-runs a payout, releases only yield to its ops wallet, detects that the DVV vault is drifting below benchmark, and queues a governance action from the same interface. The result is a real agent control plane for Lido, not a one-off dashboard.

### Demo script

1. This treasury holds `250 wstETH`, but only the yield is spendable. Principal is locked in `stETH` terms at the contract level.
2. I click `Run Winning Demo`. The agent first uses MCP `dry_run` to simulate the plan.
3. Now it spends `2.4 wstETH` of yield. Principal is still safe above the floor.
4. The monitor flags the DVV vault in plain English because it is lagging the benchmark while allocation is falling.
5. Finally, the same MCP surface queues a governance action. One interface, three Lido asks covered.
