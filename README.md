<img src="assets/banner.png" alt="Merger EPS Toolkit" width="100%">

Does an acquisition raise or lower the buyer's earnings per share, and what can the market do with that number? This library answers it for a deal paid with new shares, with debt-financed cash, or a mix. It comes from a postgraduate mergers-and-acquisitions course, where the same exercise was solved in a spreadsheet.

> **What this shows:** Deal maths for M&A: EPS accretion and dilution, payment method, breakeven synergies, and the difference between a naive and a rational market reaction.

The companies and numbers are **fictional** (Northwind buys Bluewater).

![EPS accretion by payment method](docs/accretion.png)

## What it answers

| Question | Function |
|---|---|
| How many shares are issued, and who owns the combined company? | `shares_issued`, `ownership` |
| What is the new EPS, and is the deal accretive or dilutive? | `combined_eps`, `accretion` |
| What happens to the buyer's share price if the market keeps its old P/E ("EPS illusion") versus applies a blended P/E? | `new_price`, `value_per_share_change` |
| How much do cash, debt interest, tax and synergies change the result? | `combined_earnings`, `Deal(...)` |
| How much synergy makes the deal EPS-neutral? What is the highest premium before it turns dilutive? | `breakeven_synergies`, `breakeven_premium` |

## The idea in four lines

1. For an all-stock deal the buyer issues `offer value / buyer share price` new shares.
2. New EPS = combined earnings / (old shares + new shares). The deal is accretive when the buyer's P/E is higher than the P/E it pays for the target (offer value / target earnings).
3. A naive market keeps the buyer's old P/E on the new EPS, so the price seems to rise. A rational market uses the earnings-weighted P/E of both companies. Without premium and synergies it returns the old price: the higher EPS created no value.
4. Cash deals use after-tax interest on the new debt. Synergies enter after tax.

## Run it

```bash
pip install -r requirements.txt
python src/run.py --chart docs/accretion.png
pytest
```

The output of the example is in `data/demo_output.txt`.

## How it was checked

The stock-for-stock calculation was compared with two worked exercises from the course spreadsheet (shares issued, new EPS, price under both market assumptions): all four numbers of each exercise match. The tests in `tests/` use small invented numbers with hand-calculated results and identities:

- accretion is exactly zero when the buyer's P/E equals the offer P/E, and the breakeven premium of an all-stock deal equals `buyer P/E / target P/E - 1`;
- a rational market gives a 0% price change without premium or synergies;
- breakeven synergies make the accretion exactly zero;
- ownership shares add up to 100%.

## Limits

- One period (first-year EPS); no purchase-price allocation, goodwill or amortisation of intangibles.
- No transaction fees, no refinancing of the target's debt, no options or convertibles.
- The market reaction is the two textbook cases, not a forecast of a real price.
- Teaching-level tool, not investment advice.
