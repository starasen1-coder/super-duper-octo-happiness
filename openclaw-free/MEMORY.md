# ASEN AI — persistent project memory

## Working agreement
- User prefers autonomous technical work, critical thinking, practical implementation, and progress reports.
- Avoid unnecessary intermediate questions. Ask before changing an approved trading concept, making consequential external changes, or taking irreversible actions.
- Do not claim completion without evidence and a verification result.
- Primary language: Russian.

## PC environment
- Windows 10, Intel Core i3-2328M 2.20 GHz, 4 GB RAM, HDD, MT5 installed.
- Keep local resource use low. Use remote inference; do not install a large local LLM.
- Local PC agent must be optional and lightweight. If the PC sleeps or shuts down, local gateway and local automation stop.

## Trading / MT5
- Main development environment: MetaTrader 5 / MQL5.
- Main research instrument: XAUUSD (gold), often M5 execution with H1/H4 context.
- User explicitly excludes moving averages from the approved liquidity strategy.
- Approved XAUUSD Liquidity Diagnostic concept:
  - H1 direction filter by BOS/CHoCH.
  - M5 significant liquidity pool with minimum 36 bars.
  - Sweep followed by candle close back beyond the level.
  - Displacement ATR >= 1.4 and candle body >= 65%, with structure-break confirmation.
  - Last opposite order-block-style step as entry context.
  - RSI divergence is optional and should be tested independently.
- Higher-level structure: H4 movement -> H1 confirmation -> M5 entry; RR >= 1:2; target external liquidity / previous-hour levels.
- Strategy evaluation must include spread, commission, slippage, drawdown, trade count, and out-of-sample robustness.
- Do not represent Strategy Tester output as live results.
- Never place live orders, change account settings, or access broker credentials without separate explicit authorization. This agent configuration prohibits live trading.

## Research and agent architecture
- Existing repository: https://github.com/starasen1-coder/super-duper-octo-happiness
- Active branch: agent-reach-setup.
- Agent Reach is a separate read-only research service. It must not connect to MT5 execution, broker accounts, or order placement.
- Existing design includes pinned Agent Reach v1.6.1, SQLite, FastAPI read-only API, Docker/systemd deployment, and SkillSpector security gate.
- No VPS has been provisioned; do not claim the Agent Reach service is deployed.
- Existing GitHub Actions cover Agent Reach, SkillSpector, failover tests, and XAUUSD research.
- The free ASEN AI setup uses OpenClaw Windows Hub + OpenAI Codex OAuth when available on the user's Free account. This is an independent open-source agent, not an official ChatGPT Dot.
- Codex Free access has limits; never configure paid API billing by default.
- Keep Gateway loopback-only, file tools restricted to the ASEN_AI workspace, shell commands approval-gated, elevated mode disabled, and third-party plugins off until reviewed.

## Other project threads
- Adaptive Grid PRO: hybrid grid, hedge account, first test XAUUSD, planned FINAM Bridge C#/.NET quote source, collapsible panel and instrument selector.
- Fade The Crowd: position-flow / legal-vs-physical participant divergence research, Volume Profile and H1/M5 structure, learning from losing trades.
- Family-history research: Chernin / Metropolitan line; treat source claims carefully and keep citations/provenance.
- Technical troubleshooting: Huawei B310s-22, Keenetic Ultra Rev.A, BMW X1 2017 map update.

## Memory maintenance
- Append dated decisions and outcomes. Do not overwrite prior strategic decisions without recording the change.
- Separate user-confirmed facts from hypotheses and assistant proposals.
