# YieldLock MCP

YieldLock MCP is a Lido-focused hackathon MVP designed to maximize the odds of winning the Lido sponsor track by collapsing all three bounty asks into one product:

- a reference MCP server for `stETH` and `wstETH`
- a principal-protected `wstETH` treasury primitive that lets agents spend only unlocked yield
- a Lido Earn vault monitor that emits plain-language alerts and is callable through MCP

The demo is deterministic by default so it stays pitch-safe during judging.

## Why this is the best Lido play

The biggest prize is the MCP server, so that has to be the center of gravity. But a bare MCP wrapper is easier to forget. YieldLock makes the MCP server memorable by tying it to a capital-protection story:

1. Treasury principal is structurally protected in stETH terms.
2. The agent can fund itself only from unlocked yield.
3. The same MCP surface can monitor vault drift and stage governance actions.

That makes the product feel like agent-native Lido infrastructure, not a demo shell around a few endpoints.

## What the MVP includes

- `server.py` local HTTP server for the demo dashboard
- `mcp_server.py` stdio MCP server with Lido tool definitions
- `engine.py` treasury logic, dry-run logic, monitor engine, and governance action formatting
- `contracts/YieldOnlyTreasury.sol` Solidity primitive for spend-yield-only treasury control
- `static/` single-screen frontend for the judge demo
- `SUBMISSION_PACKAGE.md` ready-to-paste submission copy
- `test_engine.py` lightweight unit tests for the treasury and monitor logic

## Run locally

```bash
cd /Users/danny/Documents/New\ project/lido_hackathon
python3 server.py
```

Then open [http://127.0.0.1:8770](http://127.0.0.1:8770).

## Run the MCP server

```bash
cd /Users/danny/Documents/New\ project/lido_hackathon
python3 mcp_server.py
```

The MCP server supports:

- `stake_eth`
- `wrap_steth`
- `unwrap_wsteth`
- `request_unstake`
- `query_rewards`
- `treasury_spend_yield`
- `monitor_vaults`
- `governance_vote`
- `dry_run`

## Run tests

```bash
cd /Users/danny/Documents/New\ project/lido_hackathon
python3 -m unittest test_engine.py
```

## Demo story

1. Start on the treasury panel and show the principal floor versus unlocked yield.
2. Click `Run Winning Demo`.
3. The first step is `dry_run`, which previews the payout, alert, and governance action through MCP.
4. The agent spends only `2.4 wstETH` of unlocked yield.
5. The monitor flags DVV drift in plain English.
6. The same MCP surface queues a governance action.

## Official references used

- [Lido Token Integration Guide](https://docs.lido.fi/guides/lido-tokens-integration-guide/)
- [stVaults Integration Overview](https://docs.lido.fi/stvaults/integrations/overview/)
- [Withdrawal Queue ERC-721](https://docs.lido.fi/contracts/withdrawal-queue-erc721/)
- [Guide to Lido DAO Easy Track](https://research.lido.fi/t/guide-to-lido-dao-easy-track/3507)
- [Lido on Ethereum SDK](https://docs.lido.fi/integrations/sdk/)
- [Model Context Protocol Tools](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)
