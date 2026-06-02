# Data Dictionary

| Table | Grain | Purpose |
|---|---|---|
| `vehicle_market_records.csv` | Vehicle | Vehicle attributes, modeled market values, auction conversion, quality score, flags, and analyst action |
| `market_trends.csv` | Month x segment | Retention, sale rate, days supply, and price-to-market trend signals |
| `data_quality_checks.csv` | Source exception | Attribute validation issues by source system, severity, and next step |
| `auction_observations.csv` | Auction observation | Lane-level notes, observed wholesale value, guide value, and variance |
| `pricing_review_queue.csv` | Vehicle | Ranked queue for analyst review after combining valuation, auction, and quality signals |
| `segment_market_summary.csv` | Segment | Segment rollup for retention, sale rate, days supply, quality, and above-market count |
| `app_payload.json` | App payload | Static data consumed by the browser workbench |

## Key fields

| Field | Meaning |
|---|---|
| `retention_pct` | Modeled wholesale value as a percent of original MSRP |
| `price_to_market` | Retail asking price compared with modeled market level |
| `auction_sale_rate` | Modeled auction conversion rate for similar units |
| `days_supply` | Modeled supply pressure for comparable vehicles |
| `quality_score` | Combined source confidence across option, trim, mileage, and history fields |
| `valuation_gap` | Difference between modeled wholesale value and transparent residual estimate |
| `queue_score` | Review priority after valuation, auction, source quality, and severe exception signals |
