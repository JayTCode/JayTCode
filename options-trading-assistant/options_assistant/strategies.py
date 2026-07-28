"""Defined-risk options strategies suitable for a small ($1,000-ish) account.

Every strategy here has a known, capped maximum loss BEFORE you enter the
trade. That constraint is deliberate: with a small account, a single
undefined-risk trade (naked calls, naked puts) can wipe you out entirely.

All prices are per-share; one options contract controls 100 shares, so
dollar amounts are multiplied by 100.
"""

from dataclasses import dataclass, field


CONTRACT_SIZE = 100


@dataclass
class Leg:
    """One leg of an options position."""

    kind: str          # "call" or "put"
    action: str        # "buy" or "sell"
    strike: float
    premium: float     # per-share premium paid (buy) or received (sell)

    def payoff_at(self, price: float) -> float:
        """Per-share payoff of this leg at expiration for underlying `price`."""
        if self.kind == "call":
            intrinsic = max(price - self.strike, 0.0)
        else:
            intrinsic = max(self.strike - price, 0.0)
        if self.action == "buy":
            return intrinsic - self.premium
        return self.premium - intrinsic


@dataclass
class Strategy:
    name: str
    legs: list[Leg] = field(default_factory=list)
    contracts: int = 1

    def payoff_at(self, price: float) -> float:
        """Total dollar P&L at expiration for underlying `price`."""
        per_share = sum(leg.payoff_at(price) for leg in self.legs)
        return per_share * CONTRACT_SIZE * self.contracts

    def net_debit(self) -> float:
        """Cash paid to open (positive) or received (negative), in dollars."""
        per_share = sum(
            leg.premium if leg.action == "buy" else -leg.premium for leg in self.legs
        )
        return per_share * CONTRACT_SIZE * self.contracts

    def max_loss(self) -> float:
        """Maximum possible loss in dollars (scans expiration payoffs)."""
        return -min(self._scan_payoffs())

    def max_gain(self) -> float:
        """Maximum possible gain in dollars (scans expiration payoffs).

        Returns float('inf') when upside is unbounded (e.g. a long call).
        """
        if self._unbounded_upside():
            return float("inf")
        return max(self._scan_payoffs())

    def _unbounded_upside(self) -> bool:
        top = max(leg.strike for leg in self.legs)
        return self.payoff_at(top * 10) > self.payoff_at(top * 9)

    def breakevens(self) -> list[float]:
        """Underlying prices at expiration where P&L crosses zero."""
        prices = self._price_grid()
        result = []
        for lo, hi in zip(prices, prices[1:]):
            p_lo, p_hi = self.payoff_at(lo), self.payoff_at(hi)
            if p_lo == 0:
                result.append(round(lo, 2))
            elif (p_lo < 0 < p_hi) or (p_hi < 0 < p_lo):
                # Linear interpolation — payoffs are piecewise linear in price
                be = lo + (hi - lo) * (-p_lo) / (p_hi - p_lo)
                result.append(round(be, 2))
        return sorted(set(result))

    def summary(self) -> str:
        debit = self.net_debit()
        cost_word = "debit (you pay)" if debit >= 0 else "credit (you receive)"
        lines = [
            f"Strategy: {self.name}  ({self.contracts} contract{'s' if self.contracts > 1 else ''})",
            *(
                f"  {leg.action.upper()} {leg.kind.upper()} @ strike ${leg.strike:g}"
                f" for ${leg.premium:.2f}/share"
                for leg in self.legs
            ),
            f"  Net {cost_word}: ${abs(debit):,.2f}",
            f"  Max loss:  ${self.max_loss():,.2f}",
            "  Max gain:  Unlimited" if self.max_gain() == float("inf")
            else f"  Max gain:  ${self.max_gain():,.2f}",
            f"  Breakeven at expiration: {', '.join(f'${b:,.2f}' for b in self.breakevens()) or 'n/a'}",
        ]
        if self.max_gain() == float("inf"):
            lines.append("  Reward-to-risk ratio: unbounded (but probability-weighted, not free money)")
        else:
            rr = self.max_gain() / self.max_loss() if self.max_loss() > 0 else float("inf")
            lines.append(f"  Reward-to-risk ratio: {rr:.2f}")
        return "\n".join(lines)

    def _price_grid(self) -> list[float]:
        strikes = [leg.strike for leg in self.legs]
        lo, hi = min(strikes) * 0.5, max(strikes) * 1.5
        step = (hi - lo) / 2000
        return [lo + i * step for i in range(2001)]

    def _scan_payoffs(self) -> list[float]:
        # Include price 0 and a far-above-strikes price so unbounded regions
        # of long calls/short puts are represented at the scan edges.
        return [self.payoff_at(p) for p in self._price_grid()] + [
            self.payoff_at(0.0),
            self.payoff_at(max(leg.strike for leg in self.legs) * 10),
        ]


# ---------------------------------------------------------------------------
# Strategy builders — the beginner-appropriate, defined-risk menu
# ---------------------------------------------------------------------------

def long_call(strike: float, premium: float, contracts: int = 1) -> Strategy:
    """Bullish. Max loss = premium paid. Unlimited upside.

    Simple but hard to profit with consistently: you need the stock to move
    up ENOUGH, FAST enough, to overcome time decay. Most beginners lose money
    buying short-dated out-of-the-money calls.
    """
    return Strategy("Long Call", [Leg("call", "buy", strike, premium)], contracts)


def long_put(strike: float, premium: float, contracts: int = 1) -> Strategy:
    """Bearish. Max loss = premium paid. Large (not unlimited) upside."""
    return Strategy("Long Put", [Leg("put", "buy", strike, premium)], contracts)


def bull_call_spread(
    buy_strike: float, buy_premium: float,
    sell_strike: float, sell_premium: float,
    contracts: int = 1,
) -> Strategy:
    """Bullish, defined risk AND defined reward. Cheaper than a long call.

    Buy a call at the lower strike, sell a call at a higher strike. The sold
    call caps your gain but subsidizes your cost. Often the most sensible
    bullish trade for a small account.
    """
    return Strategy(
        "Bull Call Spread (debit)",
        [Leg("call", "buy", buy_strike, buy_premium),
         Leg("call", "sell", sell_strike, sell_premium)],
        contracts,
    )


def bear_put_spread(
    buy_strike: float, buy_premium: float,
    sell_strike: float, sell_premium: float,
    contracts: int = 1,
) -> Strategy:
    """Bearish, defined risk and reward. Buy a put, sell a lower-strike put."""
    return Strategy(
        "Bear Put Spread (debit)",
        [Leg("put", "buy", buy_strike, buy_premium),
         Leg("put", "sell", sell_strike, sell_premium)],
        contracts,
    )


def bull_put_spread(
    sell_strike: float, sell_premium: float,
    buy_strike: float, buy_premium: float,
    contracts: int = 1,
) -> Strategy:
    """Neutral-to-bullish CREDIT spread: you collect premium up front.

    Sell a put, buy a further-out-of-the-money put as protection. You profit
    if the stock stays above the short strike. Win rate is typically high but
    the occasional loss is larger than the typical win — position sizing is
    everything.
    """
    return Strategy(
        "Bull Put Spread (credit)",
        [Leg("put", "sell", sell_strike, sell_premium),
         Leg("put", "buy", buy_strike, buy_premium)],
        contracts,
    )


def bear_call_spread(
    sell_strike: float, sell_premium: float,
    buy_strike: float, buy_premium: float,
    contracts: int = 1,
) -> Strategy:
    """Neutral-to-bearish credit spread: profit if stock stays below short strike."""
    return Strategy(
        "Bear Call Spread (credit)",
        [Leg("call", "sell", sell_strike, sell_premium),
         Leg("call", "buy", buy_strike, buy_premium)],
        contracts,
    )
