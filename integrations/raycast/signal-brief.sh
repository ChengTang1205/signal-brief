#!/usr/bin/env bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Signal Brief (Ticker or Top 5 News)
# @raycast.mode fullOutput
#
# Optional parameters:
# @raycast.icon ⚡
# @raycast.packageName Signal Brief
# @raycast.argument1 { "type": "text", "placeholder": "Ticker (e.g. NVDA, 0700.HK) or leave blank for Top 5", "optional": true }
#
# Documentation:
# @raycast.description Live stock technicals (MA/RSI/MACD) or today's top 5 global finance & AI signals via Signal Brief (zero API key).
# @raycast.author ChengTang1205
# @raycast.authorURL https://github.com/ChengTang1205/signal-brief

set -euo pipefail

QUERY="${1:-}"
MCP_URL="${SIGNAL_BRIEF_MCP_URL:-https://signal-brief-mcp.signal-brief-ctang.workers.dev/mcp}"

if [ -z "$QUERY" ]; then
  RESP=$(curl -sS -X POST "$MCP_URL" \
    -H "Content-Type: application/json" \
    -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_top_signals","arguments":{"category":"all","limit":5}}}')
  SB_RESP="$RESP" python3 - << 'PYEOF'
import json, os
raw = json.loads(os.environ["SB_RESP"])
data = json.loads(raw["result"]["content"][0]["text"])
gen = data.get("generated_at", "")
print(f"SIGNAL BRIEF · Top 5 Global Signals ({gen})")
print("=" * 68)
for i, s in enumerate(data.get("signals") or [], 1):
    t = s.get("title_zh") or s.get("title_orig") or ""
    src = s.get("source") or ""
    cnt = s.get("sources_count") or 1
    url = s.get("url") or ""
    imp = s.get("impact_zh") or ""
    print(f"{i}. {t}")
    print(f"   [{src} · {cnt} sources] {url}")
    if imp:
        print(f"   Impact: {imp[:110]}")
    print()
print("Interactive Terminal:", data.get("interactive_brief_url") or "https://signal-brief-e8i.pages.dev/")
PYEOF
else
  SYM=$(printf '%s' "$QUERY" | tr '[:lower:]' '[:upper:]' | xargs)
  if [[ "$SYM" =~ ^[0-9]{6}$ ]]; then
    if [[ "$SYM" == 6* ]]; then SYM="${SYM}.SS"; else SYM="${SYM}.SZ"; fi
  elif [[ "$SYM" =~ ^[0-9]{4}$ ]]; then
    SYM="${SYM}.HK"
  fi
  PAYLOAD=$(printf '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_asset_technicals","arguments":{"symbol":"%s","include_news":true}}}' "$SYM")
  RESP=$(curl -sS -X POST "$MCP_URL" -H "Content-Type: application/json" -d "$PAYLOAD")
  SB_RESP="$RESP" python3 - << 'PYEOF'
import json, os, sys
raw = json.loads(os.environ["SB_RESP"])
if raw.get("result", {}).get("isError"):
    print(raw["result"]["content"][0]["text"])
    sys.exit(1)
d = json.loads(raw["result"]["content"][0]["text"])
pct = float(d.get("pct") or 0)
sign = "+" if pct >= 0 else ""
lbl = d.get("label") or d.get("symbol") or ""
sym = d.get("symbol") or ""
px = d.get("price")
print(f"{lbl} ({sym})  |  {px}  ({sign}{pct:.2f}%)")
print("=" * 68)
l52, h52, p52 = d.get("low_52w"), d.get("high_52w"), d.get("pos_52w", "-")
if l52 is not None and h52 is not None:
    print(f"52W Range : {l52} - {h52} (pos {p52}%)")
t = d.get("technicals") or {}
if t:
    ma20, ma50, ma200 = t.get("ma20", "-"), t.get("ma50", "-"), t.get("ma200", "-")
    rsi, macd = t.get("rsi14", "-"), t.get("macd", "-")
    print(f"Technicals: MA20={ma20} | MA50={ma50} | MA200={ma200} | RSI14={rsi} | MACD={macd}")
    if t.get("verdict"):
        print("Verdict   :", t["verdict"])
rets = d.get("returns") or {}
if rets:
    r_str = " | ".join(f"{k}:{v:+.1f}%" for k, v in rets.items() if isinstance(v, (int, float)))
    if r_str:
        print("Returns   :", r_str)
news = d.get("matched_news") or []
if news:
    print("\nMatched Today News:")
    for i, n in enumerate(news[:3], 1):
        nt = n.get("title_zh") or n.get("title_orig") or ""
        ns = n.get("source") or ""
        print(f"  {i}. {nt} [{ns}]")
print("\nInteractive Chart:", d.get("interactive_chart_url") or "")
PYEOF
fi
