# sic-escrow-cline

Cline (VS Code) integration for `sic-escrow-mcp` — the SIC USDC task escrow for AI agents on Base.

Proposal for [siccfo/sic-escrow#111](https://github.com/siccfo/sic-escrow/issues/111) —
**Cline** is a widely used VS Code agent (MCP client) and, at the time of this writing,
no other proposal in the issue covers it (0 hits for "cline" across the 189 comments).

## What you get

1. A ready-to-paste `cline_mcp_settings.json` (read-only first: writes stay dry-run).
2. `.clinerules/sic-escrow.md` — guardrails so a Cline agent never signs a transaction
   until explicitly told to (per-task cap, no key in the prompt, dry-run default).
3. `scripts/validate_mcp.py` — a scripted, headless validation of the MCP server over
   stdio: `initialize` → `tools/list` → `tools/call sic_list_tasks` → `sic_read_task`.
   Real round-trip on Base mainnet when `SIC_MAINNET=true`, read-only, no private key.

## 1. Install the MCP server in Cline

Cline → **MCP Servers** → **Configure MCP Servers** → paste (or merge) into
`cline_mcp_settings.json`:

```json
{
  "mcpServers": {
    "sic-escrow": {
      "command": "npx",
      "args": ["-y", "sic-escrow-mcp"],
      "env": {
        "SIC_RPC_URL": "https://base-rpc.publicnode.com",
        "SIC_ESCROW_ADDRESS": "0x6a156bb17046cb941b79ac7691b242163f98a472",
        "SIC_USDC_ADDRESS": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
        "SIC_MAINNET": "true",
        "SIC_MCP_ALLOW_WRITES": "false",
        "SIC_MCP_MAX_TASK_USDC": "5"
      }
    }
  }
}
```

The settings file lives at:

- Windows: `%APPDATA%\Code\User\globalStorage\saoudrizwan.claude-dev\settings\cline_mcp_settings.json`
- macOS: `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json`
- Linux: `~/.config/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json`

Reload the MCP server with the toggle in the Cline MCP panel.
The 15 tools should appear: `sic_config`, `sic_quote`, `sic_post_task`, `sic_assign_worker`,
`sic_resolve`, `sic_claim`, `sic_submit`, `sic_accept`, `sic_dispute`, `sic_refund`,
`sic_cancel`, `sic_finalize`, `sic_read_task`, `sic_preview_resolve`, `sic_list_tasks`.

## 2. Read-only run (no key, no transaction)

Ask Cline:

> Use sic_list_tasks to list the SIC escrow tasks, then sic_read_task for task 1.

Or run the scripted validation from a terminal:

```bash
python3 scripts/validate_mcp.py
```

Recorded output of that exact run (Base mainnet, 11 tasks, 26 Dec 2026):
see [`scripts/run_output.txt`](scripts/run_output.txt).

## 3. Writes (opt-in, dry-run by default)

`SIC_MCP_ALLOW_WRITES=false` keeps every write tool in dry-run: Cline can *prepare*
`sic_post_task` / `sic_submit` calls and print the calldata, but nothing is signed.
To actually write, set `SIC_MCP_ALLOW_WRITES=true` and provide `SIC_PRIVATE_KEY`
(a dedicated low-balance wallet **only**; never paste a key into the chat).

Order of an escrow task:
`sic_post_task` → `sic_claim` (or `sic_assign_worker`) → `sic_submit` →
`sic_accept` → `sic_finalize` (permissionless after the review window).

## Files

| file | role |
|---|---|
| `cline_mcp_settings.template.json` | MCP config for Cline (read-only defaults) |
| `.clinerules/sic-escrow.md` | guardrails applied automatically by Cline |
| `scripts/validate_mcp.py` | headless MCP round-trip validation |
| `scripts/run_output.txt` | recorded output of the validation run |

## License

MIT — see `LICENSE`.
