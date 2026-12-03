# Inventory data dictionary

One row represents a product at a store for an observed week. The file contains 9,360 records, 12 products, five stores, and 156 distinct dates from 2023-01-01 through 2025-12-21.

| Field | Type | Meaning and treatment |
|---|---|---|
| ProductID | Text | Product identifier; retain as text |
| ProductName | Text | Product label; one consistent label per product in the source |
| Category | Text | Product category; four canonical categories after mapping eight raw labels |
| StoreID | Text | Store identifier; five distinct stores |
| Date | Date | Observed week date, YYYY-MM-DD |
| UnitsSold | Integer | Recorded product units sold at the store that week |
| UnitsInStock | Number / blank | Week-end stock according to the source report; 140 missing values |
| UnitCost | Decimal | Product cost per unit; constant within each product in this file |
| UnitPrice | Decimal | Selling price per unit; constant within each product in this file |
| Season | Text | Regular, Summer Vacation, Easter / Spring, or Holiday Season |

The source report presents monetary values as dollars; the CSV has no currency code. Week-end stock is a snapshot and should not be summed across weeks as an inventory balance.

## In-memory preparation

Map `board games` to `Board Games`, `Puzles` to `Puzzles`, `Dolls & Accessories` to `Dolls`, and `Action_Figures` to `Action Figures`. These mappings affect 179 rows.

Missing stock is filled with the median of observed stock for the same product, store, and season. Recorded zeros are preserved. The original CSV is not rewritten. The script raises an error if a required imputation group has no observed stock.

## Derived diagnostics

- Revenue: UnitsSold × UnitPrice.
- Gross profit: UnitsSold × (UnitPrice − UnitCost).
- Expected weekly units: mean observed sales for the product/store/season group.
- Low cover: cleaned stock below expected weekly units.

The expected-sales baseline uses the full sample and is not an out-of-sample forecast. Receipts, replenishment orders, supplier lead times, unmet demand, holding costs, and channel fields are not supplied.
