# Reconciliation and analytical limits

## Observed-data checks

- 9,360 rows and unique ProductID/StoreID/Date keys, with no duplicate source rows.
- 12 products × 5 stores × 156 observed weeks equals 9,360 records.
- 185,124 units sold, $4,290,966.55 revenue, and $2,263,455.35 gross profit.
- 140 missing stock values; no other source fields are missing.
- Four zero-stock records, all in holiday weeks for the same product.
- Category mapping corrects 179 records across four noncanonical labels.
- Unit prices and unit costs are constant within each product.
- There are 53, 52, and 51 observed weeks in 2023, 2024, and 2025, respectively.
- Seasonal weeks: Regular 63, Summer Vacation 40, Easter / Spring 27, Holiday Season 26.

The independently generated product, category, season, store, and year summaries reconcile to full-sample counts, units, and revenue. Financial calculations use Decimal arithmetic before presentation.

## Stock treatment

The script imputes missing week-end stock using the same product/store/season median. It does not claim to validate the source report's comparison of imputation methods. No new masking experiment or forecast validation was performed.

The expected-sales baseline is the mean observed sales for each product/store/season. Low cover means stock below that mean. Holiday sales lift is approximately 2.8908× regular sales; stock lift is approximately 2.0474× after median imputation. These are comparisons of weekly product-store averages, not causal effects.

The diagnostic differs from a measured stockout rate. Zero week-end stock does not establish how long availability was zero or how much demand was unmet. Recorded sales can be censored by stock availability. The baseline uses future observations relative to earlier rows and must not be presented as an operational forecast or backtest.

## Source-report estimates

The original PDF includes estimated lost profit, excess stock, a stock-reallocation simulation, forecast accuracy, reorder points, and a two-week supplier lead-time assumption. Those estimates depend on additional definitions and simulation choices and are not reproduced or independently validated by the accompanying script. They are not measured financial savings. Supplier lead time is not a source CSV field.

The PDF's captured visuals may carry report filters, while the README metrics use the entire CSV. The original PDF and PBIX are retained without internal changes. Structural PBIX inspection confirms six named pages and 87 saved visual definitions; it does not verify a successful Desktop refresh or all DAX results.

## Preservation and publication

The three source assets are copied to concise repository filenames without changing their contents. The preview is newly generated from the independent CSV summaries. The original Desktop folder is unchanged. The source report identifies the dataset as practice data; generation details and licensing were not supplied.
