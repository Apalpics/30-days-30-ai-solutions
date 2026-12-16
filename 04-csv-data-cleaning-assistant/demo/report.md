# Data cleaning report: `messy_orders.csv`

## Overview

| | Before | After |
|---|---|---|
| Rows | 17 | 15 |
| Columns | 9 | 9 |
| Empty rows | 1 | 0 |
| Duplicate rows | 1 | 0 |

## Column profile (before cleaning)

| Column | Detected type | Missing | Unique | Bad values | Extra spaces | Case variants |
|---|---|---|---|---|---|---|
| `order_id` | integer | 1 (5.9%) | 15 | 0 | 0 | 0 |
| `order_date` | date | 1 (5.9%) | 15 | 1 (not sure) | 0 | 0 |
| `customer_id` | text | 2 (11.8%) | 10 | 0 | 0 | 0 |
| `city` | text | 1 (5.9%) | 7 | 0 | 3 | 2 |
| `product` | text | 1 (5.9%) | 5 | 0 | 0 | 0 |
| `qty` | integer | 1 (5.9%) | 7 | 1 (three) | 0 | 0 |
| `unit_price` | number | 1 (5.9%) | 10 | 0 | 0 | 0 |
| `status` | text | 1 (5.9%) | 6 | 0 | 0 | 1 |
| `delivered_on` | date | 7 (41.2%) | 9 | 0 | 0 | 0 |

## Changes made

1. Renamed 9 column(s) to snake_case: 'Order ID' -> order_id; 'Order Date' -> order_date; 'Customer ID' -> customer_id; 'City' -> city; 'Product' -> product; 'Qty' -> qty; 'Unit Price' -> unit_price; 'Status' -> status; 'Delivered On' -> delivered_on.
2. Trimmed extra spaces in 3 cell(s).
3. Turned 3 missing-value marker(s) into real blanks ('N/A' x1, '-' x1, 'null' x1).
4. Removed 1 completely empty row(s).
5. Converted 'order_id' to integers.
6. Converted 'order_date' to dates (YYYY-MM-DD). 1 value(s) could not be read and were left blank: 'not sure'.
7. Converted 'qty' to integers. 1 value(s) could not be read and were left blank: 'three'.
8. Converted 'unit_price' to numbers.
9. Converted 'delivered_on' to dates (YYYY-MM-DD).
10. Unified spelling in 'city': 3 value(s) changed to a single form (Kuala Lumpur, Petaling Jaya).
11. Unified spelling in 'status': 5 value(s) changed to a single form (Cancelled, Delivered).
12. Removed 1 duplicate row(s).

## Worth checking by hand

- 'customer_id' looks like an ID column but has 1 blank value(s).
- 'qty' has 1 negative value(s) (-5) in a mostly positive column.
- 'qty' has 1 unusual value(s) worth checking (10).
- 'unit_price' has 1 unusual value(s) worth checking (1049).

## Summary (offline mode)

The file had 17 rows and 9 columns; 15 rows are left after cleaning.
I applied 12 cleaning steps, and 2 value(s) did not match their column's type and were left blank.
Columns with 10% or more missing values: 'customer_id' (11.8%), 'delivered_on' (41.2%).
Next steps:
- Check: 'customer_id' looks like an ID column but has 1 blank value(s).
- Check: 'qty' has 1 negative value(s) (-5) in a mostly positive column.
- Check: 'qty' has 1 unusual value(s) worth checking (10).
