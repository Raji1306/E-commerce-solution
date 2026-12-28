# E-commerce Profitability & Business Insights

**Analytics case study · Developed in December 2026**

This project uses historical e-commerce data from January to December 2018 to identify which orders deserve a closer look.

**How did a store earn an 8.44% margin while one in three orders lost money?**

I used SQLite and Python to group 1,500 sales lines into 500 orders. Of those orders, 169 lost money. The ten largest losses accounted for 8,643 of the 26,127 lost on unprofitable orders. That makes ten invoices a practical starting point for a review.

![Sales dashboard showing monthly sales and profit, payment margins and product performance](assets/dashboard.png)

[Watch the 30-second walkthrough](assets/LinkedIn_Remix.mp4) · [Explore the SQL](sql/analysis.sql) · [Read the findings](docs/findings.md)

## What stood out

| Measure | Result |
|---|---:|
| Sales | 437,771 |
| Reported profit | 36,963 |
| Profit margin | 8.44% |
| Average order value | 875.54 |
| Units sold | 5,615 |

December's two largest losses totalled 1,659. The other 39 orders earned just 55 combined. I would review the phone and table transactions first and request invoices before drawing conclusions about discounts or costs.

## Reproduce the analysis

Download Orders.csv and Details.csv from the [Madhav sample repository](https://github.com/madhumitagupt/MadhavStore-Ecommerce-Sales-Dashboard-PowerBI) into data/raw/. The sample does not specify currency. Source rows and customer names are excluded from this repository.

Use Python 3.10+ and Node.js 18+ from the repository root.

```sh
python -m pip install -r requirements.txt
python analysis/clean.py
python sql/build.py
python analysis/eda.py
python analysis/dashboard.py
python analysis/check_dashboard.py
```

Open local/Dashboard.html for the interactive web dashboard. The checks compare six web KPIs with SQLite across 43 selections. The image above shows the web version. The separate Power BI draft is generated at local/Sales.pbip. Desktop refresh and visual verification are pending.

## Analysis choices

- Sum profit within each order before counting losses. Keep the 169 loss-making orders in the analysis.
- Divide total profit by total sales to weight the margin correctly.
- 249 orders contain multiple payment labels. Filtered average order value uses matching sales divided by distinct matching orders. The SQL also groups mixed-method orders separately for whole-order comparisons.
