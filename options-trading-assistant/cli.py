#!/usr/bin/env python3
"""Options Trading Assistant CLI.

Examples:
    # Show a near-the-money options chain (free, delayed data)
    python cli.py chain AAPL
    python cli.py chain SPY --expiration 2026-09-18

    # Analyze a bull call spread: buy $100 call for $3.50, sell $105 call for $1.80
    python cli.py spread bull-call --buy 100 --buy-premium 3.50 --sell 105 --sell-premium 1.80

    # Get position sizing for a trade with $170 max loss on a $1,000 account
    python cli.py size --max-loss 170 --account 1000

    # AI critique of a trade (requires ANTHROPIC_API_KEY)
    python cli.py advise "Buy AAPL $230 call exp 2026-09-18 for $4.20. Thesis: ..."

    # Paper trading journal
    python cli.py journal open AAPL "bull call spread 230/240" --max-loss 350 --max-gain 650 \\
        --thesis "Earnings beat expected; IV low vs 3-month average" --expiration 2026-09-18
    python cli.py journal close a1b2c3d4 --pnl 120 --review "Closed at 50% of max profit per plan"
    python cli.py journal stats
"""

import argparse
import sys

from options_assistant import chain as chain_mod
from options_assistant import journal, risk, strategies

DISCLAIMER = (
    "\n--\nEducational tool only — not financial advice. Options involve substantial "
    "risk of loss. Paper trade before risking real money.\n"
)


def cmd_chain(args):
    snap = chain_mod.fetch_chain(args.ticker, args.expiration)
    print(chain_mod.format_chain(chain_mod.near_the_money(snap, width=args.width)))


def _build_spread(args):
    builders = {
        "bull-call": lambda: strategies.bull_call_spread(
            args.buy, args.buy_premium, args.sell, args.sell_premium, args.contracts),
        "bear-put": lambda: strategies.bear_put_spread(
            args.buy, args.buy_premium, args.sell, args.sell_premium, args.contracts),
        "bull-put": lambda: strategies.bull_put_spread(
            args.sell, args.sell_premium, args.buy, args.buy_premium, args.contracts),
        "bear-call": lambda: strategies.bear_call_spread(
            args.sell, args.sell_premium, args.buy, args.buy_premium, args.contracts),
    }
    return builders[args.kind]()


def cmd_spread(args):
    strat = _build_spread(args)
    print(strat.summary())
    print()
    sizing = risk.size_position(args.account, strat.max_loss() / strat.contracts)
    print(sizing.summary())
    print(DISCLAIMER)


def cmd_single(args):
    builder = strategies.long_call if args.kind == "call" else strategies.long_put
    strat = builder(args.strike, args.premium, args.contracts)
    print(strat.summary())
    print()
    sizing = risk.size_position(args.account, strat.max_loss() / strat.contracts)
    print(sizing.summary())
    print(DISCLAIMER)


def cmd_size(args):
    print(risk.size_position(args.account, args.max_loss).summary())


def cmd_advise(args):
    from options_assistant import advisor
    print(advisor.analyze_trade(args.trade, account_size=args.account))
    print(DISCLAIMER)


def cmd_journal(args):
    if args.action == "open":
        trade_id = journal.open_trade(
            ticker=args.ticker,
            strategy=args.strategy,
            max_loss=args.max_loss,
            max_gain=args.max_gain,
            thesis=args.thesis,
            expiration=args.expiration,
            contracts=args.contracts,
        )
        print(f"Opened paper trade [{trade_id}]")
        for w in risk.account_health_check(args.account, journal.total_open_risk()):
            print(f"⚠️  {w}")
    elif args.action == "close":
        trade = journal.close_trade(args.trade_id, args.pnl, args.review)
        print(f"Closed [{trade['id']}] {trade['ticker']} {trade['strategy']}: "
              f"P&L ${trade['pnl']:,.2f}")
    else:
        print(journal.stats())


def main():
    parser = argparse.ArgumentParser(
        description="Options Trading Assistant — learn, analyze, and paper trade.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--account", type=float, default=1000.0,
                        help="Account size in dollars (default: 1000)")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("chain", help="Show an options chain (delayed data via yfinance)")
    p.add_argument("ticker")
    p.add_argument("--expiration", help="YYYY-MM-DD (default: nearest ~30+ days out)")
    p.add_argument("--width", type=int, default=6, help="Strikes shown each side of spot")
    p.set_defaults(func=cmd_chain)

    p = sub.add_parser("spread", help="Analyze a two-leg vertical spread")
    p.add_argument("kind", choices=["bull-call", "bear-put", "bull-put", "bear-call"])
    p.add_argument("--buy", type=float, required=True, help="Strike of the long leg")
    p.add_argument("--buy-premium", type=float, required=True)
    p.add_argument("--sell", type=float, required=True, help="Strike of the short leg")
    p.add_argument("--sell-premium", type=float, required=True)
    p.add_argument("--contracts", type=int, default=1)
    p.set_defaults(func=cmd_spread)

    p = sub.add_parser("single", help="Analyze a long call or long put")
    p.add_argument("kind", choices=["call", "put"])
    p.add_argument("--strike", type=float, required=True)
    p.add_argument("--premium", type=float, required=True)
    p.add_argument("--contracts", type=int, default=1)
    p.set_defaults(func=cmd_single)

    p = sub.add_parser("size", help="Position sizing for a known max loss")
    p.add_argument("--max-loss", type=float, required=True,
                   help="Max loss per contract, in dollars")
    p.set_defaults(func=cmd_size)

    p = sub.add_parser("advise", help="AI critique of a trade (needs ANTHROPIC_API_KEY)")
    p.add_argument("trade", help="Plain-English description of the candidate trade")
    p.set_defaults(func=cmd_advise)

    p = sub.add_parser("journal", help="Paper trading journal")
    jsub = p.add_subparsers(dest="action", required=True)

    jo = jsub.add_parser("open", help="Record a new paper trade")
    jo.add_argument("ticker")
    jo.add_argument("strategy", help='e.g. "bull call spread 230/240"')
    jo.add_argument("--max-loss", type=float, required=True)
    jo.add_argument("--max-gain", type=float, required=True)
    jo.add_argument("--thesis", required=True,
                    help="WHY this trade — specific and falsifiable")
    jo.add_argument("--expiration", default="")
    jo.add_argument("--contracts", type=int, default=1)

    jc = jsub.add_parser("close", help="Close a paper trade")
    jc.add_argument("trade_id")
    jc.add_argument("--pnl", type=float, required=True, help="Realized P&L in dollars")
    jc.add_argument("--review", required=True,
                    help="What happened vs. the thesis; what you learned")

    jsub.add_parser("stats", help="Show account stats and open positions")
    p.set_defaults(func=cmd_journal)

    args = parser.parse_args()
    try:
        args.func(args)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
