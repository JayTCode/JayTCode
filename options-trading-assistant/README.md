# Options Trading Assistant 📊

An educational toolkit for learning options trading with a small account
(~$1,000), with optional AI-powered trade critique via the Claude API.

> **Honest framing:** no AI or strategy can guarantee trading profits, and most
> retail options buyers lose money. This project's job is to teach you the
> mechanics, enforce risk discipline, and let you prove (or disprove) your
> approach with paper trading **before** real money is at risk. Nothing here is
> financial advice.

## What it does

| Command | What it does |
|---|---|
| `python cli.py chain SPY` | Fetch a live (delayed) options chain, trimmed to near-the-money strikes |
| `python cli.py spread bull-call ...` | Analyze a vertical spread: max loss/gain, breakevens, reward-to-risk |
| `python cli.py single call ...` | Same analysis for a simple long call or put |
| `python cli.py size --max-loss 170` | Position sizing under a 5%-per-trade risk rule |
| `python cli.py advise "..."` | AI critique of your trade idea from a skeptical, risk-first mentor (Claude API) |
| `python cli.py journal ...` | Paper-trading journal: open/close trades with a thesis, track your real record |

## Quick start

```bash
cd options-trading-assistant
pip install -r requirements.txt

# analyze a spread — no API key or broker needed
python cli.py spread bull-call --buy 100 --buy-premium 3.50 --sell 105 --sell-premium 1.80
```

Optional AI analysis: get an API key at https://platform.claude.com and:

```bash
export ANTHROPIC_API_KEY=sk-ant-...
python cli.py advise "Buy AAPL 230 call / sell 240 call, Sep 18 exp, net debit \$3.50.
Thesis: services growth re-rating before earnings, IV rank under 30."
```

## Where to start

Read **[docs/GETTING_STARTED.md](docs/GETTING_STARTED.md)** — it lays out a
4-phase path: learn the mechanics → paper trade (20–30 logged trades) →
evaluate honestly → only then consider real money.

## Design choices (and why)

- **Defined-risk strategies only.** Long options and vertical spreads — every
  trade has a known max loss before entry. Naked options are how small accounts die.
- **5% max risk per trade.** With $1,000, that's $50 — small on purpose. A normal
  losing streak shouldn't be fatal.
- **The journal is the product.** A written thesis on entry and a review on exit,
  for every trade. Your closed-trade record is the only evidence that matters.
- **The AI is a critic, not an oracle.** It reviews structure, sizing, and
  reasoning. It is prompted to never predict prices and never recommend real money.

## Disclaimer

Educational use only. Not financial, investment, or tax advice. Options involve
substantial risk and are not suitable for everyone. Past (paper) performance
does not indicate future results.
