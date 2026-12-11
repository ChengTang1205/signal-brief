#!/usr/bin/env node
/**
 * Signal Brief Local Stdio MCP Bridge (Zero Dependencies, Node >= 18).
 *
 * Bridges standard MCP stdio JSON-RPC 2.0 (newline-delimited) to Signal Brief's
 * public Streamable HTTP Remote MCP endpoint (or a custom self-hosted Worker URL
 * via SIGNAL_BRIEF_MCP_URL).
 *
 * Usage:
 *   npx -y github:ChengTang1205/signal-brief
 *   node mcp-stdio/index.mjs
 */

import readline from "node:readline";

const ENDPOINT = (
  process.env.SIGNAL_BRIEF_MCP_URL ||
  "https://signal-brief-mcp.signal-brief-ctang.workers.dev/mcp"
).trim();

const rl = readline.createInterface({
  input: process.stdin,
  crlfDelay: Infinity,
});

function writeOut(obj) {
  process.stdout.write(`${JSON.stringify(obj)}\n`);
}

async function forwardMessage(rawLine) {
  const trimmed = rawLine.trim();
  if (!trimmed) return;

  let msg;
  try {
    msg = JSON.parse(trimmed);
  } catch {
    writeOut({
      jsonrpc: "2.0",
      id: null,
      error: { code: -32700, message: "Parse error: invalid JSON" },
    });
    return;
  }

  const isNotification = msg.id === undefined || msg.id === null;
  try {
    const res = await fetch(ENDPOINT, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
        "User-Agent": "signal-brief-mcp-stdio/1.3.0",
      },
      body: JSON.stringify(msg),
    });

    if (res.status === 202 || res.status === 204 || isNotification) {
      return;
    }
    const text = await res.text();
    if (!text.trim()) return;
    const parsed = JSON.parse(text);
    writeOut(parsed);
  } catch (err) {
    if (!isNotification) {
      writeOut({
        jsonrpc: "2.0",
        id: msg.id,
        error: {
          code: -32603,
          message: `Upstream MCP bridge error: ${err && err.message ? err.message : String(err)}`,
        },
      });
    }
  }
}

let queue = Promise.resolve();
rl.on("line", (line) => {
  queue = queue.then(() => forwardMessage(line));
});
