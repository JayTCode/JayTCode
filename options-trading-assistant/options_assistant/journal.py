"""Paper trading journal — the most important tool in this project.

Every trade (paper or real) gets logged with a thesis on entry and a review
on exit. After 20-30 paper trades you'll have real evidence about whether
your approach works, BEFORE any real money is at risk.
"""

import json
import uuid
import datetime as dt
from pathlib import Path

JOURNAL_PATH = Path.home() / ".options_journal.json"
STARTING_PAPER_BALANCE = 1000.00


def _load() -> dict:
    if JOURNAL_PATH.exists():
        return json.loads(JOURNAL_PATH.read_text())
    return {"starting_balance": STARTING_PAPER_BALANCE, "trades": []}


def _save(data: dict) -> None:
    JOURNAL_PATH.write_text(json.dumps(data, indent=2))


def open_trade(
    ticker: str,
    strategy: str,
    max_loss: float,
    max_gain: float,
    thesis: str,
    expiration: str = "",
    contracts: int = 1,
) -> str:
    """Record a new paper trade. Returns the trade id."""
    data = _load()
    trade_id = uuid.uuid4().hex[:8]
    data["trades"].append({
        "id": trade_id,
        "opened": dt.date.today().isoformat(),
        "ticker": ticker.upper(),
        "strategy": strategy,
        "contracts": contracts,
        "expiration": expiration,
        "max_loss": round(max_loss, 2),
        "max_gain": round(max_gain, 2),
        "thesis": thesis,
        "status": "open",
        "closed": None,
        "pnl": None,
        "review": None,
    })
    _save(data)
    return trade_id


def close_trade(trade_id: str, pnl: float, review: str) -> dict:
    """Close a trade with its realized P&L and a written review."""
    data = _load()
    for trade in data["trades"]:
        if trade["id"] == trade_id and trade["status"] == "open":
            trade["status"] = "closed"
            trade["closed"] = dt.date.today().isoformat()
            trade["pnl"] = round(pnl, 2)
            trade["review"] = review
            _save(data)
            return trade
    raise ValueError(f"No open trade with id {trade_id!r}")


def open_positions() -> list[dict]:
    return [t for t in _load()["trades"] if t["status"] == "open"]


def total_open_risk() -> float:
    return sum(t["max_loss"] for t in open_positions())


def stats() -> str:
    data = _load()
    closed = [t for t in data["trades"] if t["status"] == "closed"]
    opened = open_positions()
    balance = data["starting_balance"] + sum(t["pnl"] for t in closed)

    lines = [
        f"Paper account balance: ${balance:,.2f} "
        f"(started at ${data['starting_balance']:,.2f})",
        f"Open positions: {len(opened)}  |  capital at risk: ${total_open_risk():,.2f}",
        f"Closed trades: {len(closed)}",
    ]
    if closed:
        wins = [t for t in closed if t["pnl"] > 0]
        losses = [t for t in closed if t["pnl"] <= 0]
        lines.append(f"Win rate: {len(wins) / len(closed):.0%} ({len(wins)}W / {len(losses)}L)")
        if wins:
            lines.append(f"Average win:  ${sum(t['pnl'] for t in wins) / len(wins):,.2f}")
        if losses:
            lines.append(f"Average loss: ${sum(t['pnl'] for t in losses) / len(losses):,.2f}")
        lines.append(f"Total P&L: ${sum(t['pnl'] for t in closed):,.2f}")
    if len(closed) < 20:
        lines.append(
            f"\nNote: {len(closed)} closed trades is not yet a meaningful sample. "
            "Aim for 20-30 paper trades before drawing conclusions — and before "
            "considering real money."
        )

    if opened:
        lines.append("\nOpen positions:")
        for t in opened:
            lines.append(
                f"  [{t['id']}] {t['ticker']} {t['strategy']} x{t['contracts']} "
                f"(opened {t['opened']}, exp {t['expiration'] or '?'}, "
                f"max loss ${t['max_loss']:,.2f}) — {t['thesis'][:60]}"
            )
    return "\n".join(lines)
