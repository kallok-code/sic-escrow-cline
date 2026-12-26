#!/usr/bin/env python3
"""Validate the SIC escrow MCP server end-to-end over stdio (JSON-RPC 2.0).

Steps:
  1. spawn `npx -y sic-escrow-mcp`
  2. initialize (protocol + capabilities)
  3. tools/list  -> print every advertised tool
  4. tools/call on the read-only listing tool
  5. print the raw result (proof of a real round-trip)

Read-only: this script never signs a transaction and never needs a private key.
"""
import json
import os
import subprocess
import sys
import threading

ENV = os.environ.copy()
ENV.setdefault("SIC_MAINNET", "true")
ENV.setdefault("SIC_RPC_URL", "https://base-rpc.publicnode.com")
ENV.setdefault("SIC_ESCROW_ADDRESS", "0x6a156bb17046cb941b79ac7691b242163f98a472")
ENV.setdefault("SIC_USDC_ADDRESS", "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913")


class Mcp:
    def __init__(self):
        self.p = subprocess.Popen(
            "npx -y sic-escrow-mcp",
            shell=True,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=ENV,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )
        self._id = 0
        threading.Thread(target=self._drain_err, daemon=True).start()

    def _drain_err(self):
        for _ in self.p.stderr:
            pass

    def send(self, method, params=None, notify=False):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        if not notify:
            self._id += 1
            msg["id"] = self._id
        self.p.stdin.write(json.dumps(msg) + "\n")
        self.p.stdin.flush()
        if notify:
            return None
        while True:
            line = self.p.stdout.readline()
            if not line:
                raise RuntimeError("MCP server closed stdout")
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if obj.get("id") == self._id:
                return obj


def main():
    m = Mcp()
    init = m.send(
        "initialize",
        {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "cline-validation", "version": "0.1.0"},
        },
    )
    print("initialize ->", json.dumps(init.get("result", {}).get("serverInfo", {}), ensure_ascii=False))
    m.send("notifications/initialized", {}, notify=True)

    tools = m.send("tools/list", {})
    names = [t["name"] for t in tools.get("result", {}).get("tools", [])]
    print("tools/list ->", names)

    for t in tools.get("result", {}).get("tools", []):
        print("  -", t["name"], "|", (t.get("description") or "")[:100].replace("\n", " "))

    # find a read-only listing/reading tool
    listing = next((n for n in names if "list" in n.lower()), None)
    if not listing:
        print("no listing tool advertised; stopping")
        return 1
    res = m.send("tools/call", {"name": listing, "arguments": {}})
    content = res.get("result", {}).get("content", [])
    text = "".join(c.get("text", "") for c in content if isinstance(c, dict))
    print(f"tools/call {listing} -> {len(text)} chars")
    print(text[:1200])
    m.p.terminate()
    return 0


if __name__ == "__main__":
    sys.exit(main())
