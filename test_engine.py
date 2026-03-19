from __future__ import annotations

import unittest

from engine import LidoAgentEngine, ToolExecutionError


class YieldLockEngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = LidoAgentEngine()

    def test_treasury_spend_preserves_principal(self) -> None:
        before_floor = self.engine.state.treasury.principal_floor_steth
        result = self.engine.call_tool(
            "treasury_spend_yield",
            {
                "wsteth_amount": 2.4,
                "recipient": "0xOpsB0t0000000000000000000000000000000000",
                "purpose": "ops",
            },
        )

        self.assertGreaterEqual(result["remaining_steth_value"], before_floor)
        self.assertEqual(self.engine.state.treasury.last_spend_wsteth, 2.4)

    def test_treasury_rejects_principal_breach(self) -> None:
        with self.assertRaises(ToolExecutionError):
            self.engine.call_tool(
                "treasury_spend_yield",
                {
                    "wsteth_amount": 20.0,
                    "recipient": "0xOpsB0t0000000000000000000000000000000000",
                    "purpose": "bad spend",
                },
            )

    def test_dry_run_does_not_mutate_live_state(self) -> None:
        balance_before = self.engine.state.treasury.wsteth_balance
        self.engine.call_tool(
            "dry_run",
            {
                "actions": [
                    {
                        "name": "treasury_spend_yield",
                        "arguments": {
                            "wsteth_amount": 2.4,
                            "recipient": "0xOpsB0t0000000000000000000000000000000000",
                            "purpose": "ops",
                        },
                    }
                ]
            },
        )

        self.assertEqual(self.engine.state.treasury.wsteth_balance, balance_before)

    def test_monitor_flags_dvv(self) -> None:
        result = self.engine.call_tool("monitor_vaults", {"min_severity": 50})
        self.assertGreaterEqual(result["alert_count"], 1)
        self.assertEqual(result["top_alert"]["vault"], "DVV Vault")


if __name__ == "__main__":
    unittest.main()
