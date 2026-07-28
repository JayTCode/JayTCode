"""Position sizing and risk rules for a small options account.

The single biggest reason small accounts blow up is position sizing, not
strategy selection. These rules are conservative on purpose.
"""

from dataclasses import dataclass

# With ~$1,000, risking more than 5% ($50) on any one trade means a normal
# losing streak (5-6 losses in a row happens to everyone) does severe damage.
MAX_RISK_PCT_PER_TRADE = 0.05
MAX_TOTAL_DEPLOYED_PCT = 0.50  # never have more than half the account in open trades


@dataclass
class SizingResult:
    contracts: int
    risk_per_contract: float
    total_risk: float
    account_size: float
    warnings: list[str]

    def summary(self) -> str:
        lines = [
            f"Account size: ${self.account_size:,.2f}",
            f"Max loss per contract: ${self.risk_per_contract:,.2f}",
            f"Suggested contracts: {self.contracts}",
            f"Total risk if suggested size is used: ${self.total_risk:,.2f}"
            f" ({self.total_risk / self.account_size:.1%} of account)",
        ]
        for w in self.warnings:
            lines.append(f"⚠️  {w}")
        return "\n".join(lines)


def size_position(account_size: float, max_loss_per_contract: float) -> SizingResult:
    """Suggest how many contracts to trade given the strategy's max loss.

    Rule: risk at most MAX_RISK_PCT_PER_TRADE of the account on one trade.
    """
    warnings = []
    budget = account_size * MAX_RISK_PCT_PER_TRADE
    contracts = int(budget // max_loss_per_contract) if max_loss_per_contract > 0 else 0

    if contracts == 0:
        warnings.append(
            f"Even ONE contract risks ${max_loss_per_contract:,.2f}, which exceeds the "
            f"{MAX_RISK_PCT_PER_TRADE:.0%} risk budget (${budget:,.2f}) for a "
            f"${account_size:,.0f} account. Look for a cheaper spread (narrower strikes, "
            f"lower-priced underlying) or skip the trade."
        )

    total = contracts * max_loss_per_contract
    if max_loss_per_contract > account_size * 0.20:
        warnings.append(
            "A single contract of this trade risks more than 20% of your account. "
            "This is the kind of trade that ends small accounts — strongly consider passing."
        )

    return SizingResult(
        contracts=contracts,
        risk_per_contract=max_loss_per_contract,
        total_risk=total,
        account_size=account_size,
        warnings=warnings,
    )


def account_health_check(account_size: float, open_risk: float) -> list[str]:
    """Warnings about overall account exposure across all open positions."""
    warnings = []
    if open_risk > account_size * MAX_TOTAL_DEPLOYED_PCT:
        warnings.append(
            f"Total capital at risk (${open_risk:,.2f}) exceeds "
            f"{MAX_TOTAL_DEPLOYED_PCT:.0%} of the account. Consider closing or "
            "reducing positions before opening new ones."
        )
    return warnings
