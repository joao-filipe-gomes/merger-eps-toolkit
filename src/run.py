"""Worked example (fictional): python src/run.py [--chart docs/accretion.png]"""
import argparse

from merger import (Company, Deal, accretion, blended_pe, breakeven_premium, breakeven_synergies, combined_eps,
                    new_price, ownership, shares_issued, value_per_share_change)

BUYER = Company("Northwind", price=40.0, eps=2.0, shares=1_000_000)    # P/E 20
TARGET = Company("Bluewater", price=24.0, eps=2.0, shares=400_000)     # P/E 12


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--chart", default=None); a = ap.parse_args()
    print(f"Buyer P/E {BUYER.pe:.1f} | target P/E {TARGET.pe:.1f} | blended P/E {blended_pe(BUYER, TARGET):.2f}\n")
    cases = {
        "All stock, no premium": Deal(),
        "All stock, 30% premium": Deal(premium=0.30),
        "All cash (debt 5%), 30% premium": Deal(premium=0.30, stock_share=0.0),
        "50/50, 30% premium": Deal(premium=0.30, stock_share=0.5),
        "All stock, 30% premium, 600k synergies": Deal(premium=0.30, synergies_pre_tax=600_000),
    }
    print(f"{'Deal':<42}{'New EPS':>9}{'EPS':>8}{'Naive px':>10}{'Rational px':>13}")
    for name, d in cases.items():
        print(f"{name:<42}{combined_eps(BUYER, TARGET, d):>9.3f}{accretion(BUYER, TARGET, d):>8.1%}"
              f"{value_per_share_change(BUYER, TARGET, d, 'naive'):>10.1%}"
              f"{value_per_share_change(BUYER, TARGET, d, 'rational'):>13.1%}")
    d = cases["All stock, 30% premium"]
    old, new = ownership(BUYER, TARGET, d)
    print(f"\nAll stock, 30% premium: {shares_issued(BUYER, TARGET, d):,.0f} new shares; old holders keep {old:.1%}")
    print(f"Synergies for EPS neutrality: {breakeven_synergies(BUYER, TARGET, d):,.0f} pre-tax a year")
    print(f"Highest premium that is not dilutive (all stock): {breakeven_premium(BUYER, TARGET, Deal()):.1%}")

    if a.chart:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        prem = [p / 100 for p in range(0, 101, 2)]
        fig, ax = plt.subplots(figsize=(7.5, 4))
        for label, share, colour in (("All stock", 1.0, "#005966"), ("50/50", 0.5, "#6b7280"), ("All cash (debt)", 0.0, "#e69f00")):
            ax.plot([100 * p for p in prem], [100 * accretion(BUYER, TARGET, Deal(premium=p, stock_share=share)) for p in prem],
                    color=colour, label=label)
        ax.axhline(0, color="grey", lw=0.8)
        ax.set(xlabel="Premium paid over the target's market price (%)", ylabel="EPS accretion (%)",
               title="EPS accretion by payment method (fictional)")
        ax.grid(alpha=0.25); ax.legend(frameon=False); fig.tight_layout(); fig.savefig(a.chart, dpi=130)


if __name__ == "__main__":
    main()
