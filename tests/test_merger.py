import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from merger import (Company, Deal, accretion, blended_pe, breakeven_premium, breakeven_synergies, combined_earnings,
                    combined_eps, new_debt, new_price, offer_value, ownership, shares_issued,
                    value_per_share_change)

A = Company("Buyer", price=50.0, eps=2.5, shares=1000.0)    # P/E 20
B = Company("Target", price=20.0, eps=2.0, shares=500.0)    # P/E 10


def test_company_ratios():
    assert A.pe == pytest.approx(20) and B.earnings == pytest.approx(1000) and B.market_cap == pytest.approx(10000)


def test_all_stock_by_hand():
    d = Deal()
    assert shares_issued(A, B, d) == pytest.approx(10000 / 50)       # target value / buyer price
    assert combined_eps(A, B, d) == pytest.approx((2500 + 1000) / 1200)


def test_accretive_when_buyer_pe_above_offer_pe_and_dilutive_below():
    assert accretion(A, B, Deal()) > 0                  # buyer P/E 20 > offer P/E 10
    assert accretion(A, B, Deal(premium=1.5)) < 0       # offer P/E 25 > 20
    assert accretion(A, B, Deal(premium=1.0)) == pytest.approx(0, abs=1e-12)   # offer P/E 20 = buyer P/E


def test_rational_market_creates_no_value_without_premium_or_synergies():
    assert value_per_share_change(A, B, Deal(), "rational") == pytest.approx(0, abs=1e-12)
    assert value_per_share_change(A, B, Deal(), "naive") == pytest.approx(accretion(A, B, Deal()))


def test_blended_pe_is_between_the_two():
    assert B.pe < blended_pe(A, B) < A.pe
    assert blended_pe(A, B) == pytest.approx((20 * 2500 + 10 * 1000) / 3500)


def test_cash_deal_uses_after_tax_interest_and_no_new_shares():
    d = Deal(stock_share=0.0, debt_rate=0.05, tax_rate=0.20)
    assert shares_issued(A, B, d) == 0 and new_debt(B, d) == pytest.approx(10000)
    assert combined_earnings(A, B, d) == pytest.approx(3500 - 10000 * 0.05 * 0.8)


def test_mix_splits_the_price():
    d = Deal(stock_share=0.5)
    assert shares_issued(A, B, d) == pytest.approx(100) and new_debt(B, d) == pytest.approx(5000)


def test_synergies_are_taxed():
    d = Deal(synergies_pre_tax=100, tax_rate=0.25)
    assert combined_earnings(A, B, d) == pytest.approx(3500 + 75)


def test_premium_raises_the_price_and_the_share_count():
    assert offer_value(B, Deal(premium=0.3)) == pytest.approx(13000)
    assert shares_issued(A, B, Deal(premium=0.3)) == pytest.approx(260)


def test_ownership_adds_to_one():
    old, new = ownership(A, B, Deal(premium=0.2))
    assert old + new == pytest.approx(1) and 0 < new < 0.5


def test_breakeven_synergies_make_the_deal_neutral():
    d = Deal(premium=1.5, tax_rate=0.2)
    s = breakeven_synergies(A, B, d)
    assert s > 0
    assert accretion(A, B, Deal(premium=1.5, tax_rate=0.2, synergies_pre_tax=s)) == pytest.approx(0, abs=1e-12)
    assert breakeven_synergies(A, B, Deal()) == 0


def test_breakeven_premium_all_stock_is_pe_ratio_minus_one():
    assert breakeven_premium(A, B, Deal()) == pytest.approx(20 / 10 - 1, abs=1e-9)
    assert breakeven_premium(A, B, Deal(premium=0)) > 0


def test_bad_market_label():
    with pytest.raises(ValueError):
        new_price(A, B, Deal(), "optimistic")
