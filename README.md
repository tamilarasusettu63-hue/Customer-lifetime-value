# Customer lifetime value (LTV) and CAC

## What I did
Calculated KPIs for 1,800 sample customers from 4 acquisition channels: monthly churn rate, ARPU, CAC (marketing spend / customers), LTV (monthly gross profit / churn), LTV:CAC ratio and payback months. I drew two charts (LTV vs CAC, and retention curves) and wrote an executive summary with the answer first (BLUF).

## Files
- `customers.csv`, `marketing_spend.csv` the data (sample)
- `analysis.py` the code, `results.txt` and `ltv_by_channel.csv` the outputs
- `ltv-vs-cac.png`, `retention-curves.png` the charts
- `executive-summary.md` the summary for decision makers
- `screenshots/` my screenshots

## How to run
`pip install -r requirements.txt` then `python analysis.py`

## Choices I made
(explain in your own words: why LTV by channel and not one average, why LTV:CAC, why I assumed a 60% margin, why the summary starts with the budget problem)

## One thing I would do differently
(write one thing in your own words)
