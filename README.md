# 🛰️ OnChain Sentinel

An autonomous AI agent that watches EVM wallets and tokens, scores on-chain risk, and pushes alerts. Built for operators who farm, trade, and don't want to babysit a block explorer all day.

> Not financial advice. You own your keys, you own your risk.

---

## What it does

- **Wallet watcher** — polls balances + token holdings across multiple EVM chains via public RPC (with fallback rotation).
- **Risk scorer** — flags honeypots, low-liquidity tokens, mint-authority traps, and typosquat contract names.
- **AI triage** — an LLM agent summarizes each event into a one-line verdict (`SAFE` / `WATCH` / `RUG`).
- **Alert sink** — pushes to Telegram, Discord webhook, or stdout.

## Architecture

```
  ┌─────────────┐   ┌──────────────┐   ┌─────────────┐
  │  RPC poller │──▶│  risk engine │──▶│  AI triage  │
  └─────────────┘   └──────────────┘   └──────┬──────┘
        ▲                                      │
        │           ┌──────────────┐           ▼
        └───────────│   scheduler  │     ┌───────────┐
                    └──────────────┘     │ alert sink│
                                         └───────────┘
```

## Quick start

```bash
git clone https://github.com/<you>/onchain-sentinel.git
cd onchain-sentinel
cp .env.example .env        # fill in RPC + LLM keys
pip install -r requirements.txt
python -m sentinel watch --config config.yaml
```

## Config

```yaml
chains:
  - name: base
    rpc: https://base.publicnode.com
    rpc_fallback: https://mainnet.base.org
wallets:
  - "0xYourWalletHere"
risk:
  min_liquidity_usd: 5000
  flag_mint_authority: true
alerts:
  telegram_chat_id: "-100..."
```

## Roadmap

- [ ] Solana support (Helius RPC)
- [ ] Mempool sniping hooks
- [ ] Local LLM fallback (llama.cpp)
- [ ] Web dashboard

## License

MIT
