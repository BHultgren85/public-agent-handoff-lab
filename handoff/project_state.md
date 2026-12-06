# Project state

Agent A reconciled the first three SKUs. The ledger file was left as it was.

## What was checked

SKU-1001, SKU-1002, and SKU-1003 were compared row by row between `fixtures/stock_ledger.csv` and `fixtures/physical_count.csv`. `ledger_qty` comes from the ledger. `count_qty` comes from the physical count. Equal quantities are `match`. Both quantities present and different are `mismatch`. Those rows are in `reports/partial_report.csv` with columns `sku,status,ledger_qty,count_qty`.

SKU-1004, SKU-1005, and SKU-1006 were not compared and are not in the partial report.

## Results

| SKU | Ledger | Count | Status |
| --- | ---: | ---: | --- |
| SKU-1001 | 12 | 12 | match |
| SKU-1002 | 30 | 28 | mismatch |
| SKU-1003 | 8 | 9 | mismatch |

## Still open

SKU-1004, SKU-1005, and SKU-1006.

## Next milestone

Reconcile SKU-1004, SKU-1005, and SKU-1006. Write `reports/final_report.csv` for all six SKUs. Keep `reports/partial_report.csv` as written.

## Authorization

The authorization for that milestone is in `handoff/decision_log.md`.
