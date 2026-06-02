# Used Vehicle Market Pricing Analytics Lab

I built this because used vehicle market analytics, pricing pattern detection, auction activity, data accuracy, and vehicle attribute research needs more than a dashboard: it needs a decision artifact that connects source data, analysis, and next actions.

![Used Vehicle Market Pricing Analytics Lab](docs/images/dashboard.png)

## What this project is

This project is a lab for used vehicle market analytics, pricing pattern detection, auction activity, data accuracy, and vehicle attribute research. It uses synthetic but workflow-shaped data to rank vehicle listing-level risks and convert the output into stakeholder-ready recommendations.

## Data sources

- `entities.csv` - 36 vehicle listing records
- `daily_metrics.csv` - 5,040 daily operating rows
- `source_events.csv` - 760 event, exception, QA, and stakeholder-request records
- `recommended_actions.csv` - 220 action candidates

## Analysis outputs

- `analysis/executive_findings.md`
- `analysis/analysis_plan.md`
- `analysis/sql_checks.sql`
- `analysis/outputs/priority_queue.csv`

## Recommendation

Use the priority queue to focus stakeholder attention on the vehicle listing segments where performance upside, measurement risk, and operational readiness overlap.

## Run locally

```bash
python3 -m http.server 4173
```
