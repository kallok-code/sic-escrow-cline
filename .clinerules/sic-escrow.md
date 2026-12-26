# SIC escrow rules for Cline

These rules apply whenever the `sic-escrow` MCP server is enabled.

1. **Read first.** Start with `sic_list_tasks` and `sic_read_task`. Do not attempt a write
   until the user has asked for a specific escrow action on a specific task id.
2. **Dry-run by default.** Writes are dry-run unless `SIC_MCP_ALLOW_WRITES=true`.
   Never change that flag yourself; only the user can.
3. **No key in the prompt.** Never ask for, print, or paste `SIC_PRIVATE_KEY`. The key
   belongs in the MCP server `env` block, in a dedicated low-balance wallet.
4. **Respect the cap.** `SIC_MCP_MAX_TASK_USDC` (default 5 USDC) is a hard ceiling.
   Quote with `sic_quote` before posting: fee is 50 bps, worker receives amount minus fee.
5. **Amounts are base units.** USDC has 6 decimals: 1 USDC = 1000000.
6. **Lifecycle.** post → claim (or assign_worker) → submit → accept → finalize.
   A dispute is opened with `sic_dispute` during the review window only.
7. **Testnet first.** On local Anvil or Base Sepolia (chain ids 31337 / 1337 / 84532)
   exercise the full cycle before touching Base mainnet (8453 requires `SIC_MAINNET=true`).
8. **Contract is unaudited and capped.** Keep tasks small, never escrow funds you cannot lose.
9. **Report the id.** Every write returns a task id and tx hash — echo them back to the user.
