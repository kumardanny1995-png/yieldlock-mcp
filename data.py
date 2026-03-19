from __future__ import annotations

from engine import TOOL_DEFINITIONS


TRACK_BREAKDOWN = {
    "explicit": [
        "Show Lido-native agent functionality, not a generic wallet wrapper.",
        "Support the core stETH and wstETH lifecycle: stake, unstake, wrap, unwrap, and reward introspection.",
        "Expose governance actions and a safe dry-run path so autonomous agents can act without blind writes.",
        "For bonus coverage, prove a treasury primitive that limits agents to yield only and show a useful vault monitor.",
    ],
    "implicit": [
        "The biggest prize is the MCP server, so judges want infrastructure other agents can actually plug into.",
        "Safety is a differentiator. A dry-run surface plus principal protection makes AI execution look credible instead of reckless.",
        "A winning demo should feel operational in under 90 seconds: money in, yield unlocked, alert generated, governance action staged.",
    ],
    "impressiveDemo": "An agent treasury already holds wstETH. The MCP server dry-runs a plan, spends only unlocked yield, detects a real-looking vault drift alert, and queues a governance action from the same tool surface.",
}


WINNING_IDEA = {
    "name": "YieldLock MCP",
    "one_liner": "A Lido-native Agent Treasury OS where AI agents act through a reference MCP server, can spend only unlocked wstETH yield, and continuously monitor Lido Earn vault drift.",
    "why_it_wins": "It turns all three Lido asks into one coherent product: the MCP server is the main artifact, the yield-only treasury proves safety, and the monitor makes the system feel production-ready rather than like a protocol wrapper.",
}


PRODUCT_DEFINITION = {
    "problem": "AI agents should be able to manage staking operations and pay for themselves from yield, but protocols need guardrails before they let software touch treasury capital.",
    "concept": "YieldLock MCP gives agents a native Lido control plane. Capital sits inside a principal-protected wstETH treasury contract. The agent interacts through MCP tools for stake, wrap, unwrap, unstake, rewards, vault monitoring, and governance. The contract only releases unlocked yield, never principal.",
    "why_this_track": "This sponsor track is really rewarding agent-native protocol access plus agent safety. YieldLock makes Lido positions composable for any AI agent while showing a concrete capital-protection primitive judges can trust immediately.",
}


MVP_SCOPE = {
    "user_flow": [
        "A treasury deposits wstETH into the YieldOnlyTreasury contract and assigns an agent key.",
        "The agent queries rewards and runs a policy dry run through MCP before spending anything.",
        "If the dry run is safe, the agent spends only unlocked yield to fund an ops wallet.",
        "The same agent monitors Lido Earn vault positions, compares APY versus external benchmarks, and emits a plain-language alert.",
        "If needed, the agent prepares or queues a governance action from the same MCP surface.",
    ],
    "core_features": [
        "Reference MCP server with stake, unstake, wrap, unwrap, query rewards, monitor vaults, governance vote, and dry_run.",
        "Solidity treasury primitive that enforces principal safety in stETH terms while allowing wstETH yield spending.",
        "Deterministic watchlist and alert engine for Lido Earn vault drift.",
        "Single-screen demo dashboard with trace, tool registry, treasury proof, and submission copy.",
    ],
    "real_vs_simulated": {
        "real": [
            "Treasury math, dry-run semantics, MCP method surface, tool schemas, alert generation, and governance-action formatting.",
            "A real Solidity contract primitive for yield-only treasury control.",
        ],
        "simulated": [
            "Onchain settlement, Lido contract calls, vault APYs, benchmark feeds, and governance submission hashes.",
            "The demo uses deterministic protocol snapshots so judging never depends on live RPC conditions.",
        ],
    },
}


ARCHITECTURE = {
    "frontend": "Production target is Next.js + Tailwind with a single operator console. In this workspace the MVP ships as a static SPA that mirrors the same component boundaries and is served locally without Node.",
    "backend": "Production target is FastAPI exposing the MCP gateway, policy engine, and monitor adapters. The hackathon MVP uses a zero-dependency Python HTTP server plus a real stdio MCP server entrypoint.",
    "integrations": [
        "Lido staking and wstETH lifecycle tools",
        "Withdrawal queue requests",
        "Lido Earn vault monitor adapter",
        "Governance action formatter for Lido DAO / Easy Track",
        "Treasury policy engine enforcing spend-yield-only constraints",
    ],
    "data_flow": [
        "Agent tool call -> dry_run -> policy checks -> optional execution -> audit log",
        "Vault snapshot -> benchmark comparison -> allocation drift detection -> plain-language alert",
        "Treasury contract state -> rewards query -> spendable yield calculation -> payout guard",
    ],
}


CODE_STRUCTURE = [
    {"path": "lido_hackathon/server.py", "purpose": "Local demo API server and static file host"},
    {"path": "lido_hackathon/mcp_server.py", "purpose": "StdIO MCP server exposing Lido tools"},
    {"path": "lido_hackathon/engine.py", "purpose": "Treasury logic, tool execution, dry-run handling, and alert engine"},
    {"path": "lido_hackathon/data.py", "purpose": "Track strategy, product copy, and source metadata"},
    {"path": "lido_hackathon/contracts/YieldOnlyTreasury.sol", "purpose": "Principal-protected wstETH treasury primitive"},
    {"path": "lido_hackathon/static/index.html", "purpose": "Single-screen judge-facing dashboard"},
    {"path": "lido_hackathon/static/app.js", "purpose": "Client rendering and interaction handlers"},
    {"path": "lido_hackathon/static/styles.css", "purpose": "Visual system tuned for the pitch demo"},
    {"path": "lido_hackathon/test_engine.py", "purpose": "Lightweight unit tests for treasury safety and monitor behavior"},
    {"path": "lido_hackathon/SUBMISSION_PACKAGE.md", "purpose": "Ready-to-paste submission content"},
]


DEMO_FLOW = [
    "Start on the treasury card and show that 296 stETH-equivalent principal is locked by policy while unlocked yield is visible separately.",
    "Run the winning demo. The first step is an MCP dry_run, not a blind execution.",
    "Show that the agent releases only 2.4 wstETH of unlocked yield to the ops wallet and the principal floor still holds.",
    "Immediately jump to the vault monitor panel and read the plain-language DVV alert aloud.",
    "End on the governance panel to show the same MCP surface can queue a Lido DAO or Easy Track action.",
]


SUBMISSION_CONTENT = {
    "project_description": "YieldLock MCP is a Lido-native Agent Treasury OS. It gives any AI agent a reference MCP server for staking, wrapping, unwrapping, unstaking, rewards introspection, vault monitoring, and governance actions. Treasury capital sits inside a principal-protected wstETH contract that only releases unlocked staking yield, so the agent can fund operations without ever touching principal.",
    "one_line_pitch": "The reference MCP server for Lido positions, with a treasury contract that lets agents spend yield but never principal.",
    "sixty_second_pitch": "Most agent demos can move money, but they still look unsafe. YieldLock MCP changes that for Lido. We built the reference MCP server for stETH and wstETH, including stake, unstake, wrap, unwrap, rewards, vault monitoring, governance actions, and dry_run. On top of that, we added a principal-protected treasury contract where the agent can only spend unlocked wstETH yield. In the demo, the agent dry-runs a payout, releases only yield to its ops wallet, detects that the DVV vault is drifting below benchmark, and queues a governance action from the same interface. The result is a real agent control plane for Lido, not a one-off dashboard.",
    "demo_script": [
        "This treasury holds 250 wstETH, but only the yield is spendable. Principal is locked in stETH terms at the contract level.",
        "I click Run Demo. The agent first uses MCP dry_run to simulate the full plan.",
        "Now it spends 2.4 wstETH of yield. Principal still sits safely above the floor.",
        "Next, the monitor flags the DVV vault in plain English because it is lagging the external benchmark while allocation is falling.",
        "Finally, the same MCP surface queues a governance action. One interface, three Lido bounty asks covered.",
    ],
}


README_POINTS = [
    "Reference MCP server for stETH and wstETH operations",
    "Yield-only treasury primitive that keeps principal untouchable",
    "Lido Earn vault monitor with benchmark-based plain-language alerts",
    "Deterministic demo flow for a 60-90 second hackathon pitch",
]


SOURCES = [
    {
        "title": "Lido Token Integration Guide",
        "url": "https://docs.lido.fi/guides/lido-tokens-integration-guide/",
        "note": "Official Lido guide covering stETH and wstETH behavior, including wrapping and integration patterns.",
    },
    {
        "title": "Lido Docs: stVaults Integration Overview",
        "url": "https://docs.lido.fi/stvaults/integrations/overview/",
        "note": "Official docs describing Lido's vault architecture and vault families such as stRATEGY, GGV, and DVV.",
    },
    {
        "title": "Lido Docs: Withdrawal Queue ERC-721",
        "url": "https://docs.lido.fi/contracts/withdrawal-queue-erc721/",
        "note": "Official reference for the withdrawal request flow that backs the unstake tool.",
    },
    {
        "title": "Lido DAO: Easy Track Guide",
        "url": "https://research.lido.fi/t/guide-to-lido-dao-easy-track/3507",
        "note": "Official Lido governance guide for fast-track motions and the operator ergonomics behind governance actions.",
    },
    {
        "title": "Lido on Ethereum SDK",
        "url": "https://docs.lido.fi/integrations/sdk/",
        "note": "Official SDK reference supporting the case for agent-native protocol tooling.",
    },
    {
        "title": "Model Context Protocol Tools",
        "url": "https://modelcontextprotocol.io/specification/2025-06-18/server/tools",
        "note": "Official MCP tool interface reference used for the stdio MCP server shape.",
    },
]


def build_brief_payload() -> dict:
    return {
        "trackBreakdown": TRACK_BREAKDOWN,
        "winningIdea": WINNING_IDEA,
        "productDefinition": PRODUCT_DEFINITION,
        "mvpScope": MVP_SCOPE,
        "architecture": ARCHITECTURE,
        "codeStructure": CODE_STRUCTURE,
        "demoFlow": DEMO_FLOW,
        "submissionContent": SUBMISSION_CONTENT,
        "readmePoints": README_POINTS,
        "sources": SOURCES,
        "toolCatalog": TOOL_DEFINITIONS,
    }
