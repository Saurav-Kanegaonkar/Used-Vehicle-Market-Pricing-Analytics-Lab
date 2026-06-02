-- Used vehicle pricing analyst checks

-- 1. Segment trend and auction conversion watch.
select
  segment,
  avg(retention_pct) as avg_retention_pct,
  avg(auction_sale_rate) as avg_auction_sale_rate,
  avg(days_supply) as avg_days_supply
from vehicle_market_records
group by 1
order by avg_auction_sale_rate asc;

-- 2. Vehicle records where published value may need review.
select
  vehicle_id,
  year,
  make,
  model,
  region,
  valuation_gap,
  price_to_market,
  quality_score,
  analyst_action
from pricing_review_queue
where abs(valuation_gap) > 2500
   or price_to_market > 1.06
   or quality_score < 78
order by queue_score desc;

-- 3. Data quality exceptions by source system.
select
  source_system,
  issue_type,
  count(*) as issue_count
from data_quality_checks
group by 1, 2
order by issue_count desc;
