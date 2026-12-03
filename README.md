# Inventory Performance & Replenishment Analysis

**Portfolio case study by Aditya Anand** · 9,360 weekly records · 12 products · 5 stores · 156 observed weeks

An inventory analysis covering sales contribution, seasonal demand, stock availability, and replenishment priorities. The project combines a six-page Power BI dashboard, a business case study, and reproducible CSV calculations to show where a better inventory mix warrants testing.

**[Read the case study](inventory-case-study.pdf)** · **[Download the Power BI dashboard](inventory-dashboard.pbix)** · **[Explore the data](inventory.csv)** · **[Data dictionary](data-dictionary.md)**

![Seasonal sales and stock lift, with category revenue contribution](inventory-preview.png)

## Business questions

- Which products and categories contribute the most sales and gross profit?
- How does seasonal sales growth compare with stock availability?
- Where is stock below a typical week of sales?
- Which inventory and replenishment changes should be tested before peak demand?

## Verified performance

These figures are independently recalculated across the full CSV, before any dashboard filters.

| Metric | Result |
|---|---:|
| Product-store-week records | 9,360 |
| Products / stores / observed weeks | 12 / 5 / 156 |
| Units sold | 185,124 |
| Revenue | $4,290,966.55 |
| Gross profit | $2,263,455.35 |
| Gross margin | 52.75% |
| Missing stock counts | 140 (1.50% of records) |
| Category labels standardized | 179 records |
| Observed zero week-end stock records | 4 |

Monetary values follow the accompanying report's dollar convention; the CSV has no currency field. Gross profit is sales less the supplied product cost. It excludes overhead, holding costs, delivery expenses, markdowns, and other costs absent from the dataset.

## Main findings

1. **Seasonal sales grow faster than stock.** Average holiday sales per product-store-week are 2.89× regular-period sales. Average stock is 2.05× regular-period stock after the explicit imputation below.
2. **Revenue concentration matters.** Board Games account for approximately 37% of full-dataset revenue, so inventory decisions should consider product economics as well as unit volume.
3. **Zero stock and low cover are different signals.** Four source records show zero week-end stock, all for the same product during holiday weeks. The broader cover screen flags stock below one seasonal average week of sales; it does not prove that a sale was lost.
4. **Year totals need exposure context.** The dataset contains 53 observed weeks in 2023, 52 in 2024, and 51 in 2025. Compare weekly averages when assessing the trading pattern.

## Data preparation and stock-cover method

The original `inventory.csv` values are preserved. The analysis script applies the following transformations in memory:

- Normalize `board games → Board Games`, `Puzles → Puzzles`, `Dolls & Accessories → Dolls`, and `Action_Figures → Action Figures`.
- Fill a missing stock value with the median observed stock for the same **ProductID, StoreID, and Season**. A group with no observed stock raises an error rather than silently using zero.
- Keep recorded zeros as zeros.
- Define expected weekly units as mean observed `UnitsSold` for that same product/store/season group.
- Flag a record when its cleaned week-end stock is below that seasonal mean.

The cover calculation is a descriptive, in-sample diagnostic. It is not a forecast, a service-level probability, or a measurement of unmet demand. Fractional medians are retained for analysis rather than treated as physical order quantities. Stock is a snapshot, so the summaries use weekly averages instead of adding stock counts across time as if they were sales.

## Explore the Power BI report

The supplied PBIX contains six named pages and 87 saved visual definitions:

| Page | Focus |
|---|---|
| Executive Overview | Headline performance and inventory priorities |
| Seasonality & Forecast | Seasonal patterns and source forecast views |
| Overstock | Stock cover and excess inventory views |
| Stockouts & Lost Sales | Coverage risk and estimated lost-sales views |
| Reorder Points & Actions | Replenishment and action priorities |
| Data Notes & Assumptions | Definitions and analytical assumptions |

Download `inventory-dashboard.pbix` and open it in Microsoft Power BI Desktop. If refresh requests the original local CSV path, point the source to the included `inventory.csv`. The source table name may remain unchanged after the repository filename was shortened.

The PBIX and PDF are retained without internal edits. Their captured views may contain filters. Compare the full-dataset figures above only after clearing the relevant report filters. A live Desktop open/refresh, DAX evaluation, and visual validation have not been performed during repository preparation.

## Reproduce the CSV analysis

Python 3.10 or later is sufficient; only the standard library is used.

```bash
python analyze.py
```

The script writes product, category, season, store, and year summaries plus `summary.json` to `analysis/output/`. Optional `--input` and `--output` arguments override the defaults. It validates required fields, unique product/store/week keys, numeric values, category mappings, and reconciliation of segment counts, units, and revenue.

```text
Revenue       = UnitsSold × UnitPrice
GrossProfit   = UnitsSold × (UnitPrice − UnitCost)
GrossMargin   = SUM(GrossProfit) / SUM(Revenue)
CleanStock    = recorded stock, or product/store/season median if missing
ExpectedUnits = product/store/season mean observed UnitsSold
LowCover      = CleanStock < ExpectedUnits
```

## Recommendations and limits

Use the findings to prioritize a peak-season pilot: review low-cover products, challenge excess stock allocations, validate supplier lead times, and track coverage weekly. Evaluate changes against actual availability, sales, holding costs, and inventory investment.

The supplied case study also includes estimated lost profit, a stock-mix simulation, a 2026 forecast, and a two-week supplier lead-time assumption. These advanced estimates are **source-reported** and are not reproduced or independently validated by `analyze.py`. The claimed improvement from reallocating stock is a scenario, not a demonstrated commercial result. Actual lost sales cannot be established from weekly sales and week-end stock alone.

## Files

| File | Purpose |
|---|---|
| `inventory.csv` | Supplied product-store-week data, with values unchanged |
| `inventory-dashboard.pbix` | Supplied six-page Power BI dashboard |
| `inventory-case-study.pdf` | Supplied 12-page case study, retaining its original presentation |
| `inventory-preview.png` | Independently rebuilt seasonality and category preview |
| `analyze.py` | Reproducible observed metrics and stock-cover diagnostics |
| `data-dictionary.md` | Fields, units, and missing-value treatment |
| `analysis-notes.md` | Reconciliation controls and scope boundaries |

The accompanying report describes this as a practice dataset. Its external source, generation method, and redistribution licence were not supplied. No new licence is asserted for the supplied assets.

**Skills demonstrated:** inventory analytics, data cleaning, seasonal analysis, KPI definition, Power BI interpretation, reconciliation, replenishment diagnostics, and business communication.
