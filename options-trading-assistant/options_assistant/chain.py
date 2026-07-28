"""Fetch live options chain data via yfinance (free, delayed data).

Delayed data is perfectly fine for learning and paper trading. If you ever
trade live, your broker's real-time chain is what you'd actually use.
"""

from dataclasses import dataclass


@dataclass
class ChainSnapshot:
    ticker: str
    spot: float
    expiration: str
    calls: list[dict]
    puts: list[dict]


def fetch_chain(ticker: str, expiration: str | None = None) -> ChainSnapshot:
    """Fetch the options chain for a ticker.

    expiration: 'YYYY-MM-DD'. If omitted, uses the nearest listed expiration
    that is at least ~30 days out (short-dated options decay fastest and are
    the least forgiving for beginners).
    """
    import datetime as dt

    import yfinance as yf

    tk = yf.Ticker(ticker)
    expirations = tk.options
    if not expirations:
        raise ValueError(f"No listed options found for {ticker!r}")

    if expiration is None:
        target = dt.date.today() + dt.timedelta(days=30)
        candidates = [e for e in expirations if dt.date.fromisoformat(e) >= target]
        expiration = candidates[0] if candidates else expirations[-1]
    elif expiration not in expirations:
        raise ValueError(
            f"{expiration} is not a listed expiration for {ticker}. "
            f"Available: {', '.join(expirations[:8])}..."
        )

    spot = tk.history(period="1d")["Close"].iloc[-1]
    chain = tk.option_chain(expiration)

    keep = ["strike", "lastPrice", "bid", "ask", "volume", "openInterest", "impliedVolatility"]

    def slim(df):
        return df[keep].fillna(0).to_dict("records")

    return ChainSnapshot(
        ticker=ticker.upper(),
        spot=round(float(spot), 2),
        expiration=expiration,
        calls=slim(chain.calls),
        puts=slim(chain.puts),
    )


def near_the_money(snapshot: ChainSnapshot, width: int = 6) -> ChainSnapshot:
    """Trim the chain to `width` strikes on each side of the spot price."""

    def trim(rows: list[dict]) -> list[dict]:
        ordered = sorted(rows, key=lambda r: abs(r["strike"] - snapshot.spot))
        kept = ordered[: width * 2]
        return sorted(kept, key=lambda r: r["strike"])

    return ChainSnapshot(
        ticker=snapshot.ticker,
        spot=snapshot.spot,
        expiration=snapshot.expiration,
        calls=trim(snapshot.calls),
        puts=trim(snapshot.puts),
    )


def format_chain(snapshot: ChainSnapshot) -> str:
    header = (
        f"{snapshot.ticker} @ ${snapshot.spot:,.2f} — expiration {snapshot.expiration}\n"
        f"{'':>10} {'CALLS':^38} | {'PUTS':^38}\n"
        f"{'strike':>10} {'bid':>8} {'ask':>8} {'vol':>8} {'OI':>8} | "
        f"{'bid':>8} {'ask':>8} {'vol':>8} {'OI':>8}"
    )
    puts_by_strike = {p["strike"]: p for p in snapshot.puts}
    rows = []
    for c in snapshot.calls:
        p = puts_by_strike.get(c["strike"], {})
        marker = " <— spot" if abs(c["strike"] - snapshot.spot) < 2.5 else ""
        rows.append(
            f"{c['strike']:>10.2f} {c['bid']:>8.2f} {c['ask']:>8.2f} "
            f"{int(c['volume']):>8d} {int(c['openInterest']):>8d} | "
            f"{p.get('bid', 0):>8.2f} {p.get('ask', 0):>8.2f} "
            f"{int(p.get('volume', 0)):>8d} {int(p.get('openInterest', 0)):>8d}{marker}"
        )
    return "\n".join([header, *rows])
