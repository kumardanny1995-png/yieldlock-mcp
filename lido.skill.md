# Lido Skill for YieldLock MCP

This skill gives an AI agent the minimum safe mental model for acting on Lido positions through `YieldLock MCP`.

## Core concepts

- `stETH` is the liquid staking asset that represents ETH staked through Lido.
- `stETH` is rebasing on Ethereum mainnet. Its balance changes as rewards accrue.
- `wstETH` is the wrapped, non-rebasing form of `stETH`.
- `wstETH` is usually the safer integration primitive for contracts and cross-chain systems because the token balance stays fixed while value accrues through the exchange rate.

## Safe operating rules

1. Use `dry_run` before any write action.
2. Use `query_rewards` before `treasury_spend_yield`.
3. Never assume `wstETH` principal equals spendable budget.
4. Principal safety is measured in `stETH` terms, not raw `wstETH` balance.
5. For human-facing actions, explain whether the output is a preview or a committed action.

## When to use each tool

- `stake_eth`
  Use when fresh ETH should be staked into Lido.

- `wrap_steth`
  Use when a rebasing `stETH` position needs to become contract-safe or bridge-safe.

- `unwrap_wsteth`
  Use when the user specifically needs `stETH` semantics again.

- `request_unstake`
  Use when the user wants to exit toward ETH through Lido's withdrawal queue.

- `query_rewards`
  Use before any treasury payout. This exposes principal floor, total value, and unlocked yield.

- `treasury_spend_yield`
  Use only for budgeted payouts that must not touch principal.

- `monitor_vaults`
  Use to compare Lido Earn vault positions against benchmarks and explain drift in plain language.

- `governance_vote`
  Use to prepare or queue governance actions with rationale.

## Treasury-specific rule

`YieldOnlyTreasury` holds `wstETH` but locks principal in `stETH` terms. That means:

- the agent can spend only the unlocked yield
- the agent must not infer budget from token balance alone
- after each payout, the remaining `wstETH` must still convert to at least the principal floor

## Human-readable explanation pattern

For each action, answer in this order:

1. What changed
2. Why it changed
3. Whether the action was only simulated or actually executed
4. Whether principal remains safe

## Demo framing

The strongest 60-second Lido story is:

1. show the principal floor
2. run `dry_run`
3. spend only unlocked yield
4. show a vault alert
5. end on a governance action
