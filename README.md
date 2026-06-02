# Used Vehicle Market Pricing Analytics Lab

Portfolio artifact for an automotive analyst role focused on used-vehicle market trends, pricing patterns, auction activity, vehicle data accuracy, and report-ready business insight. The project models how an analyst can move from raw vehicle attributes and auction observations to a prioritized review queue.

## Portfolio surfaces

![Market pulse cockpit](docs/images/market-pulse.png)

**Market pulse cockpit:** summarizes retention, auction sale rate, data quality, review load, segment softness, and recent market movement so an analyst can spot where values may be shifting.

![Vehicle pricing review queue](docs/images/pricing-review.png)

**Vehicle pricing review queue:** ranks individual vehicles by valuation variance, price-to-market ratio, auction softness, source confidence, and data quality issues, then shows the recommended analyst action.

![Data quality and auction observer](docs/images/data-quality-auction.png)

**Data quality and auction observer:** groups trim, option, mileage, condition, regional, and duplicate-listing exceptions next to auction notes so pricing findings can be defended before they are shared.

## What this project demonstrates

- Used-vehicle pricing analysis using year, make, model, trim, mileage, condition, region, auction channel, MSRP, wholesale value, retail ask, and sale-rate signals.
- A transparent residual value model that adjusts for age, mileage, condition, region, channel, and demand instead of hiding the logic inside a black-box model.
- Analyst workflow design for reviewing vehicle data accuracy, auction conversion, comparable pricing, and report-ready recommendations.
- Reproducible synthetic data generation with documented assumptions.

## Data

The dataset is synthetic because wholesale auction feeds, VIN history data, and licensed valuation records are proprietary. The generator in `scripts/score_operating_data.py` creates deterministic workflow-shaped data using a fixed random seed.

The generated data is modeled on common used-vehicle valuation structures:

- Vehicle attributes include segment, region, auction channel, model year, make, model, trim, mileage, condition, MSRP, wholesale value, and retail ask.
- Retention starts from segment-level assumptions, then changes with age, mileage deviation, condition grade, auction channel, regional premium or discount, and demand index.
- Auction sale rate and days supply are varied by demand and segment volatility.
- Data quality scores combine option completeness, trim confidence, mileage confidence, and history confidence.
- Queue score increases when valuation variance, low sale rate, above-market ask, high days supply, poor data quality, or severe source issues appear.

Generated files:

| File | Purpose |
|---|---|
| `data/vehicle_market_records.csv` | Vehicle-level market and pricing records |
| `data/market_trends.csv` | Monthly segment retention, sale-rate, days-supply, and price-to-market signals |
| `data/data_quality_checks.csv` | Source validation exceptions for vehicle attributes |
| `data/auction_observations.csv` | Simulated auction lane observations and guide variance notes |
| `analysis/outputs/pricing_review_queue.csv` | Ranked vehicle review queue |
| `analysis/outputs/segment_market_summary.csv` | Segment-level rollup used by the app |
| `analysis/outputs/app_payload.json` | Static payload consumed by the browser artifact |

## Analysis outputs

- `analysis/analysis_plan.md`
- `analysis/executive_findings.md`
- `analysis/sql_checks.sql`
- `analysis/outputs/summary.json`

## Scope

This artifact does not claim to represent real company performance, real auction transactions, or real vehicle valuations. It is a defensible synthetic analyst workflow for showing how market trend review, vehicle-level pricing review, auction observation, and source data QA can work together.

## Run locally

```bash
python3 scripts/score_operating_data.py
python3 -m http.server 5187
```

Then open `http://localhost:5187`.
