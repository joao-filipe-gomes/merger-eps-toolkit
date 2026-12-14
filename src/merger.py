"""EPS accretion / dilution of an acquisition, and what the market may do with it.

Companies are described by price per share, earnings per share and number of shares. The deal
is paid with new shares, with debt-financed cash, or a mix. All amounts are in the same currency
unit, and earnings are net income.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Company:
    name: str
    price: float
    eps: float
    shares: float

    @property
    def earnings(self) -> float:
        return self.eps * self.shares

    @property
    def market_cap(self) -> float:
        return self.price * self.shares

    @property
    def pe(self) -> float:
        return self.price / self.eps


@dataclass(frozen=True)
class Deal:
    premium: float = 0.0          # offer price above the target's market price
    stock_share: float = 1.0      # fraction paid with new acquirer shares (the rest is cash from new debt)
    debt_rate: float = 0.05       # pre-tax interest on the debt raised for the cash part
    tax_rate: float = 0.21
    synergies_pre_tax: float = 0.0   # yearly pre-tax cost or revenue synergies
    new_share_price: float | None = None   # issue price; defaults to the acquirer's current price


def offer_value(target: Company, deal: Deal) -> float:
    """Price paid for 100% of the target's equity."""
    return target.market_cap * (1 + deal.premium)


def shares_issued(acquirer: Company, target: Company, deal: Deal) -> float:
    price = deal.new_share_price or acquirer.price
    return offer_value(target, deal) * deal.stock_share / price


def new_debt(target: Company, deal: Deal) -> float:
    return offer_value(target, deal) * (1 - deal.stock_share)


def combined_earnings(acquirer: Company, target: Company, deal: Deal) -> float:
    """Both companies' earnings + after-tax synergies - after-tax interest on the new debt."""
    synergies = deal.synergies_pre_tax * (1 - deal.tax_rate)
    interest = new_debt(target, deal) * deal.debt_rate * (1 - deal.tax_rate)
    return acquirer.earnings + target.earnings + synergies - interest


def combined_eps(acquirer: Company, target: Company, deal: Deal) -> float:
    return combined_earnings(acquirer, target, deal) / (acquirer.shares + shares_issued(acquirer, target, deal))


def accretion(acquirer: Company, target: Company, deal: Deal) -> float:
    """Relative change of the acquirer's EPS: positive = accretive, negative = dilutive."""
    return combined_eps(acquirer, target, deal) / acquirer.eps - 1


def blended_pe(acquirer: Company, target: Company) -> float:
    """P/E of the combined firm if the market values each company's earnings at its own P/E."""
    return (acquirer.pe * acquirer.earnings + target.pe * target.earnings) / (acquirer.earnings + target.earnings)


def new_price(acquirer: Company, target: Company, deal: Deal, market: str) -> float:
    """Share price after the deal.

    market="naive": the market keeps paying the acquirer's old P/E for the higher EPS (the "EPS illusion").
    market="rational": the market applies the earnings-weighted P/E of the two companies.
    """
    eps = combined_eps(acquirer, target, deal)
    if market == "naive":
        return acquirer.pe * eps
    if market == "rational":
        return blended_pe(acquirer, target) * eps
    raise ValueError("market must be 'naive' or 'rational'")


def value_per_share_change(acquirer: Company, target: Company, deal: Deal, market: str) -> float:
    """Change of the acquirer's share price versus its price before the deal."""
    return new_price(acquirer, target, deal, market) / acquirer.price - 1


def ownership(acquirer: Company, target: Company, deal: Deal) -> tuple[float, float]:
    """Share of the combined company held by old acquirer holders and by target holders."""
    issued = shares_issued(acquirer, target, deal)
    total = acquirer.shares + issued
    return acquirer.shares / total, issued / total


def breakeven_synergies(acquirer: Company, target: Company, deal: Deal) -> float:
    """Pre-tax yearly synergies that make the deal EPS-neutral (0 accretion)."""
    base = Deal(**{**deal.__dict__, "synergies_pre_tax": 0.0})
    needed_earnings = acquirer.eps * (acquirer.shares + shares_issued(acquirer, target, base))
    gap = needed_earnings - combined_earnings(acquirer, target, base)
    return max(gap, 0.0) / (1 - deal.tax_rate)


def breakeven_premium(acquirer: Company, target: Company, deal: Deal, lo: float = -0.5, hi: float = 5.0) -> float:
    """Highest premium for which the deal is still not dilutive (bisection)."""
    def f(p):
        return accretion(acquirer, target, Deal(**{**deal.__dict__, "premium": p}))
    if f(lo) < 0:
        return lo
    if f(hi) >= 0:
        return hi
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) >= 0 else (lo, mid)
    return (lo + hi) / 2
