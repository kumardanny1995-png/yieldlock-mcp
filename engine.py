from __future__ import annotations

import copy
import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def round_amount(value: float, places: int = 4) -> float:
    return round(value + 1e-12, places)


class ToolExecutionError(Exception):
    pass


TOOL_DEFINITIONS = [
    {
        "name": "stake_eth",
        "title": "Stake ETH",
        "description": "Stake ETH through Lido and mint stETH to a recipient wallet.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "eth_amount": {"type": "number", "description": "ETH amount to stake"},
                "recipient": {"type": "string", "description": "Destination wallet"},
            },
            "required": ["eth_amount", "recipient"],
        },
    },
    {
        "name": "wrap_steth",
        "title": "Wrap stETH",
        "description": "Convert stETH into wstETH using the current exchange rate.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "steth_amount": {"type": "number", "description": "stETH amount to wrap"},
            },
            "required": ["steth_amount"],
        },
    },
    {
        "name": "unwrap_wsteth",
        "title": "Unwrap wstETH",
        "description": "Convert wstETH back into stETH at the current exchange rate.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "wsteth_amount": {"type": "number", "description": "wstETH amount to unwrap"},
            },
            "required": ["wsteth_amount"],
        },
    },
    {
        "name": "request_unstake",
        "title": "Request Unstake",
        "description": "Create a withdrawal queue request for stETH to ETH redemption.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "steth_amount": {"type": "number", "description": "stETH amount to request for withdrawal"},
                "beneficiary": {"type": "string", "description": "Wallet that receives claim rights"},
            },
            "required": ["steth_amount", "beneficiary"],
        },
    },
    {
        "name": "query_rewards",
        "title": "Query Rewards",
        "description": "Read the treasury principal floor, current value, and unlocked spendable yield.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "treasury_spend_yield",
        "title": "Spend Yield Only",
        "description": "Transfer only unlocked wstETH yield while preserving the principal floor in stETH terms.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "wsteth_amount": {"type": "number", "description": "Yield amount to spend"},
                "recipient": {"type": "string", "description": "Destination wallet"},
                "purpose": {"type": "string", "description": "Human-readable reason for the payout"},
            },
            "required": ["wsteth_amount", "recipient", "purpose"],
        },
    },
    {
        "name": "monitor_vaults",
        "title": "Monitor Vaults",
        "description": "Compare Lido Earn vault performance versus external benchmarks and explain alerts in plain language.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "min_severity": {"type": "integer", "description": "Minimum alert severity to return"},
            },
        },
    },
    {
        "name": "governance_vote",
        "title": "Governance Action",
        "description": "Prepare or queue a governance vote or Easy Track motion with human-readable rationale.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "proposal_id": {"type": "string", "description": "Proposal or motion identifier"},
                "support": {"type": "string", "description": "FOR, AGAINST, or ABSTAIN"},
                "rationale": {"type": "string", "description": "Why the action is being taken"},
                "mode": {"type": "string", "description": "dry_run or queue"},
            },
            "required": ["proposal_id", "support", "rationale"],
        },
    },
    {
        "name": "dry_run",
        "title": "Policy Dry Run",
        "description": "Simulate a sequence of Lido actions and verify that agent policy remains safe before execution.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "actions": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "arguments": {"type": "object"},
                        },
                        "required": ["name"],
                    },
                }
            },
            "required": ["actions"],
        },
    },
]


BASE_VAULTS = [
    {
        "name": "stRATEGY Vault",
        "risk": "medium",
        "apy": 7.34,
        "benchmark_apy": 6.46,
        "allocation_before": 24.0,
        "allocation_now": 31.0,
        "thesis": "Managed stVault sleeve for yield-maximizing ETH capital.",
    },
    {
        "name": "DVV Vault",
        "risk": "medium",
        "apy": 4.88,
        "benchmark_apy": 6.02,
        "allocation_before": 21.0,
        "allocation_now": 13.0,
        "thesis": "Distributed validator exposure that should not lag this hard without explanation.",
    },
    {
        "name": "GGV Vault",
        "risk": "low",
        "apy": 5.16,
        "benchmark_apy": 4.93,
        "allocation_before": 9.0,
        "allocation_now": 8.0,
        "thesis": "Curated validator basket acting as a steady low-risk sleeve.",
    },
]


@dataclass
class TreasuryState:
    principal_floor_steth: float = 296.0
    wsteth_balance: float = 250.0
    exchange_rate: float = 1.2135
    ops_wallet_wsteth: float = 4.2
    last_spend_wsteth: float = 0.0
    last_purpose: str = "No payout yet"
    last_recipient: str = "0xOps000000000000000000000000000000000000"

    def total_value_steth(self) -> float:
        return round_amount(self.wsteth_balance * self.exchange_rate)

    def spendable_yield_steth(self) -> float:
        return round_amount(max(self.total_value_steth() - self.principal_floor_steth, 0.0))

    def spendable_yield_wsteth(self) -> float:
        if self.exchange_rate <= 0:
            return 0.0
        return round_amount(self.spendable_yield_steth() / self.exchange_rate)

    def principal_locked(self) -> bool:
        return self.total_value_steth() >= round_amount(self.principal_floor_steth)

    def preview_after_spend(self, amount_wsteth: float) -> dict:
        remaining_wsteth = round_amount(self.wsteth_balance - amount_wsteth)
        remaining_steth_value = round_amount(remaining_wsteth * self.exchange_rate)
        principal_safe = remaining_steth_value >= round_amount(self.principal_floor_steth)
        return {
            "remaining_wsteth": remaining_wsteth,
            "remaining_steth_value": remaining_steth_value,
            "principal_safe": principal_safe,
            "spendable_after_wsteth": round_amount(
                max(remaining_steth_value - self.principal_floor_steth, 0.0) / self.exchange_rate
                if self.exchange_rate
                else 0.0
            ),
        }

    def spend_yield(self, amount_wsteth: float, recipient: str, purpose: str) -> dict:
        if amount_wsteth <= 0:
            raise ToolExecutionError("Yield spend amount must be positive.")
        preview = self.preview_after_spend(amount_wsteth)
        if not preview["principal_safe"]:
            raise ToolExecutionError("Requested spend would pierce the treasury principal floor.")

        self.wsteth_balance = preview["remaining_wsteth"]
        self.ops_wallet_wsteth = round_amount(self.ops_wallet_wsteth + amount_wsteth)
        self.last_spend_wsteth = round_amount(amount_wsteth)
        self.last_purpose = purpose
        self.last_recipient = recipient
        return preview


@dataclass
class DemoState:
    run_count: int = 0
    treasury: TreasuryState = field(default_factory=TreasuryState)
    tool_runs: list[dict] = field(default_factory=list)
    last_dry_run: dict | None = None
    last_monitor_report: dict | None = None
    governance_actions: list[dict] = field(default_factory=list)

    def clone(self) -> "DemoState":
        return copy.deepcopy(self)


class LidoAgentEngine:
    def __init__(self, state: DemoState | None = None) -> None:
        self.state = state or DemoState()

    def reset(self) -> DemoState:
        self.state = DemoState()
        return self.state

    def list_tools(self) -> list[dict]:
        return TOOL_DEFINITIONS

    def run_winning_demo(self) -> dict:
        self.state.run_count += 1
        sample_actions = [
            {"name": "query_rewards"},
            {
                "name": "treasury_spend_yield",
                "arguments": {
                    "wsteth_amount": 2.4,
                    "recipient": "0xOpsB0t0000000000000000000000000000000000",
                    "purpose": "Pay the autonomous ops budget without touching principal",
                },
            },
            {"name": "monitor_vaults", "arguments": {"min_severity": 50}},
            {
                "name": "governance_vote",
                "arguments": {
                    "proposal_id": "ET-2026-017",
                    "support": "FOR",
                    "rationale": "Reweight toward healthier validator exposure while DVV underperforms benchmark.",
                    "mode": "queue",
                },
            },
        ]

        preview = self.call_tool("dry_run", {"actions": sample_actions})
        spend_result = self.call_tool(
            "treasury_spend_yield",
            {
                "wsteth_amount": 2.4,
                "recipient": "0xOpsB0t0000000000000000000000000000000000",
                "purpose": "Pay the autonomous ops budget without touching principal",
            },
        )
        reward_result = self.call_tool("query_rewards", {})
        monitor_result = self.call_tool("monitor_vaults", {"min_severity": 50})
        governance_result = self.call_tool(
            "governance_vote",
            {
                "proposal_id": "ET-2026-017",
                "support": "FOR",
                "rationale": "Reweight toward healthier validator exposure while DVV underperforms benchmark.",
                "mode": "queue",
            },
        )
        timeline = [
            {
                "phase": "Dry run",
                "headline": "The agent simulates the full plan through MCP first.",
                "details": "Dry run includes yield accounting, monitor alerts, and a governance action preview before any state changes are committed.",
                "evidence": [
                    "Principal floor remains intact after the simulated payout.",
                    "DVV vault is flagged for underperforming the benchmark by 114 bps.",
                    "Governance action is preflighted before queueing.",
                ],
            },
            {
                "phase": "Spend yield",
                "headline": f"{spend_result['spend_wsteth']} wstETH is released to the ops wallet.",
                "details": "Only unlocked yield moved. The remaining wstETH balance still covers the full principal floor in stETH terms.",
                "evidence": [
                    f"Principal floor: {spend_result['principal_floor_steth']} stETH-equivalent",
                    f"Remaining value: {spend_result['remaining_steth_value']} stETH-equivalent",
                    f"Unlocked yield still available: {reward_result['spendable_yield_wsteth']} wstETH",
                ],
            },
            {
                "phase": "Monitor",
                "headline": monitor_result["top_alert"]["headline"],
                "details": monitor_result["top_alert"]["message"],
                "evidence": [
                    f"Allocation shift: {monitor_result['top_alert']['allocation_shift']} pts",
                    f"Yield spread: {monitor_result['top_alert']['spread_bps']} bps vs benchmark",
                    "Plain-language alert is returned from the same MCP surface.",
                ],
            },
            {
                "phase": "Governance",
                "headline": governance_result["headline"],
                "details": governance_result["summary"],
                "evidence": [
                    f"Venue: {governance_result['venue']}",
                    f"Action status: {governance_result['status']}",
                    "Dry run and queued action share the same parameter schema.",
                ],
            },
        ]
        return {
            "preview": preview,
            "spend": spend_result,
            "rewards": reward_result,
            "monitor": monitor_result,
            "governance": governance_result,
            "timeline": timeline,
        }

    def build_dashboard_payload(self) -> dict:
        treasury = self.state.treasury
        monitor_report = self._build_monitor_report(self.state, min_severity=0)
        top_alert = monitor_report["alerts"][0] if monitor_report["alerts"] else None
        return {
            "runCount": self.state.run_count,
            "treasury": {
                "principal_floor_steth": treasury.principal_floor_steth,
                "wsteth_balance": treasury.wsteth_balance,
                "exchange_rate": treasury.exchange_rate,
                "total_value_steth": treasury.total_value_steth(),
                "spendable_yield_wsteth": treasury.spendable_yield_wsteth(),
                "spendable_yield_steth": treasury.spendable_yield_steth(),
                "ops_wallet_wsteth": treasury.ops_wallet_wsteth,
                "last_spend_wsteth": treasury.last_spend_wsteth,
                "last_purpose": treasury.last_purpose,
                "last_recipient": treasury.last_recipient,
                "principal_locked": treasury.principal_locked(),
            },
            "monitor": monitor_report,
            "topAlert": top_alert,
            "mcp": {
                "toolCount": len(TOOL_DEFINITIONS),
                "tools": TOOL_DEFINITIONS,
                "lastDryRun": self.state.last_dry_run,
                "governanceActions": self.state.governance_actions[-3:],
            },
            "activity": self.state.tool_runs[-8:],
        }

    def call_tool(self, name: str, arguments: dict | None = None, simulate: bool = False) -> dict:
        args = arguments or {}
        if name == "dry_run":
            if "actions" not in args:
                raise ToolExecutionError("dry_run requires an actions array.")
            return self._dry_run(args["actions"])

        active_state = self.state.clone() if simulate else self.state
        result = self._execute_tool(active_state, name, args, simulated=simulate)
        if not simulate:
            self.state = active_state
        return result

    def _execute_tool(self, state: DemoState, name: str, args: dict, simulated: bool) -> dict:
        if name == "stake_eth":
            result = self._stake_eth(state, args)
        elif name == "wrap_steth":
            result = self._wrap_steth(state, args)
        elif name == "unwrap_wsteth":
            result = self._unwrap_wsteth(state, args)
        elif name == "request_unstake":
            result = self._request_unstake(state, args)
        elif name == "query_rewards":
            result = self._query_rewards(state)
        elif name == "treasury_spend_yield":
            result = self._treasury_spend_yield(state, args)
        elif name == "monitor_vaults":
            result = self._monitor_vaults(state, args)
        elif name == "governance_vote":
            result = self._governance_vote(state, args, simulated=simulated)
        else:
            raise ToolExecutionError(f"Unknown tool: {name}")

        result["tool"] = name
        result["simulated"] = simulated
        self._record_tool_run(state, name, result, simulated)
        return result

    def _record_tool_run(self, state: DemoState, tool_name: str, result: dict, simulated: bool) -> None:
        headline = result.get("headline") or result.get("summary") or tool_name
        state.tool_runs.append(
            {
                "timestamp": utc_now(),
                "tool": tool_name,
                "mode": "dry_run" if simulated else "execute",
                "headline": headline,
                "summary": result.get("summary", ""),
            }
        )

    def _dry_run(self, actions: list[dict]) -> dict:
        temp_state = self.state.clone()
        simulations = []
        for action in actions:
            action_name = action.get("name")
            if not action_name:
                raise ToolExecutionError("Each dry-run action must include a name.")
            action_args = action.get("arguments", {})
            simulations.append(self._execute_tool(temp_state, action_name, action_args, simulated=True))

        treasury = temp_state.treasury
        monitor = temp_state.last_monitor_report or self._build_monitor_report(temp_state, min_severity=0)
        result = {
            "summary": "Policy-safe dry run completed with no principal breach.",
            "principal_floor_safe": treasury.principal_locked(),
            "post_run_spendable_yield_wsteth": treasury.spendable_yield_wsteth(),
            "top_alert": monitor["alerts"][0] if monitor["alerts"] else None,
            "simulations": simulations,
        }
        self.state.last_dry_run = result
        return result

    def _stake_eth(self, state: DemoState, args: dict) -> dict:
        eth_amount = round_amount(float(args.get("eth_amount", 0.0)))
        recipient = args.get("recipient", "")
        if eth_amount <= 0:
            raise ToolExecutionError("eth_amount must be positive.")
        if not recipient:
            raise ToolExecutionError("recipient is required.")

        return {
            "headline": f"Staked {eth_amount} ETH into Lido.",
            "summary": f"{eth_amount} stETH would be minted to {recipient}.",
            "recipient": recipient,
            "eth_amount": eth_amount,
            "steth_received": eth_amount,
        }

    def _wrap_steth(self, state: DemoState, args: dict) -> dict:
        steth_amount = round_amount(float(args.get("steth_amount", 0.0)))
        if steth_amount <= 0:
            raise ToolExecutionError("steth_amount must be positive.")
        wsteth_amount = round_amount(steth_amount / state.treasury.exchange_rate)
        return {
            "headline": f"Wrapped {steth_amount} stETH into {wsteth_amount} wstETH.",
            "summary": "Wrapping converts the rebasing balance into a transferable yield-bearing unit.",
            "steth_amount": steth_amount,
            "wsteth_amount": wsteth_amount,
        }

    def _unwrap_wsteth(self, state: DemoState, args: dict) -> dict:
        wsteth_amount = round_amount(float(args.get("wsteth_amount", 0.0)))
        if wsteth_amount <= 0:
            raise ToolExecutionError("wsteth_amount must be positive.")
        steth_amount = round_amount(wsteth_amount * state.treasury.exchange_rate)
        return {
            "headline": f"Unwrapped {wsteth_amount} wstETH into {steth_amount} stETH.",
            "summary": "Unwrapping exposes the current stETH value after accrued yield.",
            "wsteth_amount": wsteth_amount,
            "steth_amount": steth_amount,
        }

    def _request_unstake(self, state: DemoState, args: dict) -> dict:
        steth_amount = round_amount(float(args.get("steth_amount", 0.0)))
        beneficiary = args.get("beneficiary", "")
        if steth_amount <= 0:
            raise ToolExecutionError("steth_amount must be positive.")
        if not beneficiary:
            raise ToolExecutionError("beneficiary is required.")

        eta = (datetime.now(timezone.utc) + timedelta(days=4)).replace(microsecond=0).isoformat().replace("+00:00", "Z")
        return {
            "headline": f"Prepared withdrawal request for {steth_amount} stETH.",
            "summary": f"Beneficiary {beneficiary} receives the claim right through the withdrawal queue.",
            "request_id": f"wd-{int(steth_amount * 1000)}",
            "eta": eta,
        }

    def _query_rewards(self, state: DemoState) -> dict:
        treasury = state.treasury
        return {
            "headline": "Read treasury principal and unlocked yield.",
            "summary": "The contract exposes how much yield is spendable without risking principal.",
            "principal_floor_steth": treasury.principal_floor_steth,
            "wsteth_balance": treasury.wsteth_balance,
            "total_value_steth": treasury.total_value_steth(),
            "spendable_yield_steth": treasury.spendable_yield_steth(),
            "spendable_yield_wsteth": treasury.spendable_yield_wsteth(),
            "exchange_rate": treasury.exchange_rate,
        }

    def _treasury_spend_yield(self, state: DemoState, args: dict) -> dict:
        amount = round_amount(float(args.get("wsteth_amount", 0.0)))
        recipient = args.get("recipient", "")
        purpose = args.get("purpose", "")
        if not recipient or not purpose:
            raise ToolExecutionError("recipient and purpose are required.")

        preview = state.treasury.spend_yield(amount, recipient, purpose)
        return {
            "headline": f"Released {amount} wstETH of unlocked yield.",
            "summary": f"Yield-only payout sent to {recipient} for: {purpose}.",
            "recipient": recipient,
            "purpose": purpose,
            "spend_wsteth": amount,
            "principal_floor_steth": state.treasury.principal_floor_steth,
            "remaining_steth_value": preview["remaining_steth_value"],
            "remaining_wsteth": preview["remaining_wsteth"],
            "spendable_after_wsteth": preview["spendable_after_wsteth"],
            "ops_wallet_wsteth": state.treasury.ops_wallet_wsteth,
        }

    def _build_monitor_report(self, state: DemoState, min_severity: int) -> dict:
        positions = []
        alerts = []
        for vault in BASE_VAULTS:
            spread_bps = round((vault["apy"] - vault["benchmark_apy"]) * 100)
            allocation_shift = round(vault["allocation_now"] - vault["allocation_before"], 1)
            severity = max(abs(spread_bps), int(abs(allocation_shift) * 8))
            status = "healthy"
            if spread_bps < -50 or allocation_shift <= -6:
                status = "alert"
            elif spread_bps < 0 or abs(allocation_shift) >= 4:
                status = "watch"

            position = {
                **vault,
                "spread_bps": spread_bps,
                "allocation_shift": allocation_shift,
                "severity": severity,
                "status": status,
            }
            positions.append(position)

            if status == "alert" and severity >= min_severity:
                alerts.append(
                    {
                        "vault": vault["name"],
                        "severity": severity,
                        "spread_bps": spread_bps,
                        "allocation_shift": allocation_shift,
                        "headline": f"{vault['name']} is drifting below benchmark while capital leaves the sleeve.",
                        "message": (
                            f"{vault['name']} trails the external benchmark by {abs(spread_bps)} bps and "
                            f"allocation moved {allocation_shift} points. The agent recommends pausing new deposits "
                            "and rotating fresh budget toward healthier Lido vault exposure."
                        ),
                    }
                )

        alerts.sort(key=lambda item: item["severity"], reverse=True)
        report = {
            "generated_at": utc_now(),
            "positions": positions,
            "alerts": alerts,
            "top_alert": alerts[0] if alerts else None,
            "alert_count": len(alerts),
        }
        state.last_monitor_report = report
        return report

    def _monitor_vaults(self, state: DemoState, args: dict) -> dict:
        min_severity = int(args.get("min_severity", 0))
        report = self._build_monitor_report(state, min_severity=min_severity)
        top_alert = report["top_alert"]
        if not top_alert:
            return {
                "headline": "All watched vaults are inside the configured alert threshold.",
                "summary": "No plain-language escalation needed right now.",
                **report,
            }
        return {
            "headline": top_alert["headline"],
            "summary": top_alert["message"],
            **report,
        }

    def _governance_vote(self, state: DemoState, args: dict, simulated: bool = False) -> dict:
        proposal_id = args.get("proposal_id", "")
        support = args.get("support", "").upper()
        rationale = args.get("rationale", "")
        mode = args.get("mode", "dry_run")
        if not proposal_id or support not in {"FOR", "AGAINST", "ABSTAIN"} or not rationale:
            raise ToolExecutionError("proposal_id, support, and rationale are required.")

        status = "dry-run only" if simulated else ("queued" if mode == "queue" else "prepared")
        action = {
            "timestamp": utc_now(),
            "proposal_id": proposal_id,
            "support": support,
            "venue": "Lido DAO / Easy Track",
            "status": status,
            "rationale": rationale,
        }
        if not simulated:
            state.governance_actions.append(action)
        return {
            "headline": f"{support} action prepared for {proposal_id}.",
            "summary": rationale,
            "proposal_id": proposal_id,
            "support": support,
            "venue": action["venue"],
            "status": status,
        }

    def mcp_result(self, tool_name: str, arguments: dict | None = None) -> dict:
        try:
            result = self.call_tool(tool_name, arguments or {})
            text_blob = json.dumps(result, indent=2)
            return {
                "content": [
                    {
                        "type": "text",
                        "text": text_blob,
                    }
                ],
                "structuredContent": result,
                "isError": False,
            }
        except ToolExecutionError as exc:
            return {
                "content": [
                    {
                        "type": "text",
                        "text": str(exc),
                    }
                ],
                "isError": True,
            }
