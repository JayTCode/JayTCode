# Getting Started — An Honest Guide to Options Trading with $1,000

## Read this first

You asked for the "best strategy to make money" with AI and $1,000. Here is the
honest answer up front, because a tool that hides this from you is a bad tool:

- **No AI, indicator, or strategy can reliably predict short-term market moves.**
  If one could, its owner would not sell it or share it.
- **Most retail options buyers lose money.** Options are a zero-sum game before
  fees; after fees, the average retail trader is net negative. Studies of
  brokerage data consistently show the majority of short-dated option buyers
  losing over time.
- **$1,000 is a small account.** That's not a reason to give up — it's a reason
  to treat capital preservation as the #1 goal. Losing $500 requires a 100% gain
  just to get back to even.
- **What AI *can* genuinely do for you:** teach you fast, check your math,
  stress-test your reasoning, catch position-sizing mistakes, and keep you
  honest via a trade journal. That is what this toolkit does.

If after all that you still want to learn options — great. It's a learnable
skill, and learning it properly is genuinely valuable. Here's the path.

## The plan: 4 phases

### Phase 1 — Learn the mechanics (1–2 weeks)

Understand these cold before anything else:

1. **Calls and puts** — the right (not obligation) to buy/sell 100 shares at a
   strike price before expiration.
2. **Premium** — what you pay (or collect). Quoted per share; multiply by 100.
3. **Time decay (theta)** — options lose value every day, all else equal.
   This is the silent killer of beginner accounts full of cheap short-dated calls.
4. **Implied volatility (IV)** — the market's priced-in expectation of movement.
   Buying options when IV is high means overpaying even when you're right on direction.
5. **The Greeks** — delta (direction), theta (time), vega (volatility). You don't
   need the math, you need the intuition.

Free resources: the Options Industry Council (optionseducation.org) and
tastylive's beginner series are solid and free. Avoid anyone selling a course
that promises returns.

### Phase 2 — Paper trade with this toolkit (4–8 weeks minimum)

```bash
cd options-trading-assistant
pip install -r requirements.txt

# Look at a real chain
python cli.py chain SPY

# Analyze a candidate spread before "trading" it
python cli.py spread bull-call --buy 560 --buy-premium 8.40 --sell 570 --sell-premium 4.10

# If it passes your checks, log it
python cli.py journal open SPY "bull call 560/570" --max-loss 430 --max-gain 570 \
    --thesis "SPY above 50-day MA, IV rank low, 45 DTE" --expiration 2026-09-18

# Get an AI critique (needs ANTHROPIC_API_KEY)
python cli.py advise "Buy SPY 560 call, sell 570 call, Sep 18 exp, net debit \$4.30. Thesis: ..."

# Close it when done and review honestly
python cli.py journal close <id> --pnl -430 --review "IV crushed after CPI; thesis was about direction but I ignored the event"

# Watch your record build
python cli.py journal stats
```

**Rules for this phase:**
- Log EVERY trade with a specific, falsifiable thesis ("SPY will close above 570
  by Sep 18 because X"), not vibes ("feels bullish").
- Complete **20–30 closed trades** before judging your results.
- Follow the sizing rules (max 5% of account at risk per trade) even though it's
  fake money — you're building the habit, not the balance.

### Phase 3 — Evaluate honestly

After 20–30 paper trades, look at `journal stats`:

- Win rate alone means nothing — a 70% win rate loses money if the losses are 3x the wins.
- Positive total P&L over 20–30 trades *might* be skill, or might be a friendly market.
- Ask: did I follow my own rules? Every rule violation in paper trading will be
  worse with real money and real emotions.

**If the paper record is negative: you just saved $1,000.** Keep practicing or
decide options aren't for you. That is a successful outcome of this project.

### Phase 4 — Real money, only if earned (optional)

If and only if Phase 3 went well:

1. **Broker:** you need one with cheap options commissions and (ideally) an API.
   - **Alpaca** — free paper trading API, options support, good for automation later.
   - **Tradier** — cheap options commissions, real API.
   - **Interactive Brokers** — most capable, steeper learning curve.
   - Robinhood/Webull work for manual trading but have no official API.
2. **Approval:** brokers require an options approval application. With $1,000
   you'll get Level 1–2 (long options, covered strategies). Spreads need Level 3
   at most brokers — you may need to start with long options only.
3. **Start smaller than you think:** first real trades should risk $25–50, not $50–100.
   Real money changes your psychology; give yourself room to feel that cheaply.
4. **Know the tax side:** short-term options gains are taxed as ordinary income (US).
   Keep records; your journal already does this.

## What about full automation?

Fully-automated AI trading is a Phase 5+ topic, and honestly: with $1,000 the
commissions, spreads, and PDT-adjacent constraints make automation a learning
exercise, not a money-maker. If you get there, Alpaca's paper API is the right
sandbox, and this project's modules (chain fetching, strategy math, sizing) are
the building blocks. Build the discipline first; the plumbing is the easy part.

## Non-negotiable safety rules

1. Never risk more than 5% of the account on one trade.
2. Never sell naked (uncovered) options. Ever. Undefined risk ends small accounts.
3. Never trade options expiring within ~2 weeks while learning (theta is brutal).
4. Never enter a trade you can't write a one-sentence falsifiable thesis for.
5. Never average down on a losing options trade.
6. The AI advisor's output is a critique, not a signal. It cannot predict prices.
