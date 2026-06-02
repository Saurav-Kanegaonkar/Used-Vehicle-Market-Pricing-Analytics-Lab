import csv
import json
import math
import random
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUTS = ROOT / "analysis" / "outputs"
ANALYSIS = ROOT / "analysis"

random.seed(20260602)

SEGMENTS = [
    {"segment": "Compact Sedan", "makes": [("Honda", "Civic"), ("Toyota", "Corolla"), ("Hyundai", "Elantra")], "msrp": (23500, 31500), "retention": 0.79, "volatility": 0.05},
    {"segment": "Midsize SUV", "makes": [("Toyota", "RAV4"), ("Honda", "CR-V"), ("Subaru", "Outback")], "msrp": (32000, 43000), "retention": 0.82, "volatility": 0.06},
    {"segment": "Full-size Pickup", "makes": [("Ford", "F-150"), ("Chevrolet", "Silverado"), ("Ram", "1500")], "msrp": (45000, 68000), "retention": 0.84, "volatility": 0.07},
    {"segment": "Luxury SUV", "makes": [("BMW", "X5"), ("Mercedes-Benz", "GLE"), ("Lexus", "RX")], "msrp": (61000, 85000), "retention": 0.73, "volatility": 0.09},
    {"segment": "EV Crossover", "makes": [("Tesla", "Model Y"), ("Ford", "Mustang Mach-E"), ("Hyundai", "IONIQ 5")], "msrp": (42000, 63000), "retention": 0.67, "volatility": 0.13},
    {"segment": "Commercial Van", "makes": [("Ford", "Transit"), ("Mercedes-Benz", "Sprinter"), ("Ram", "ProMaster")], "msrp": (44000, 72000), "retention": 0.76, "volatility": 0.08},
    {"segment": "Sports Coupe", "makes": [("Ford", "Mustang"), ("Chevrolet", "Camaro"), ("Toyota", "GR86")], "msrp": (33000, 59000), "retention": 0.78, "volatility": 0.11},
    {"segment": "Minivan", "makes": [("Toyota", "Sienna"), ("Honda", "Odyssey"), ("Chrysler", "Pacifica")], "msrp": (39000, 56000), "retention": 0.81, "volatility": 0.06},
]

REGIONS = {
    "Southeast": 1.015,
    "Midwest": 0.982,
    "Northeast": 1.006,
    "Southwest": 1.021,
    "Mountain": 1.011,
    "Pacific": 1.034,
}

CHANNELS = ["physical auction", "online auction", "dealer-to-dealer", "fleet lane"]
CONDITIONS = {
    "Clean": 1.035,
    "Average": 1.0,
    "Rough": 0.925,
    "Structural disclosure": 0.845,
}


def pct(value):
    return round(value * 100, 1)


def dollars(value):
    return int(round(value / 100) * 100)


def write_csv(path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def generate_vehicles():
    vehicles = []
    vehicle_index = 1
    for segment_meta in SEGMENTS:
        for region in REGIONS:
            for _ in range(1, 3):
                make, model = random.choice(segment_meta["makes"])
                year = random.choices([2020, 2021, 2022, 2023, 2024, 2025], weights=[8, 14, 22, 26, 20, 10])[0]
                age = 2026 - year
                msrp = dollars(random.randint(*segment_meta["msrp"]))
                trim = random.choice(["Base", "Select", "Premium", "Limited", "Touring", "Sport"])
                expected_mileage = 11800 * max(age, 1)
                mileage = int(max(4500, random.gauss(expected_mileage, 7100)))
                condition = random.choices(list(CONDITIONS), weights=[22, 57, 17, 4])[0]
                channel = random.choice(CHANNELS)
                demand_index = max(0.72, min(1.27, random.gauss(1.0, segment_meta["volatility"])))
                auction_sale_rate = max(0.34, min(0.82, random.gauss(0.59, 0.08) + (demand_index - 1) * 0.19))
                days_supply = max(12, int(random.gauss(46, 16) - (demand_index - 1) * 32))
                base_retention = segment_meta["retention"] - age * random.uniform(0.045, 0.065)
                mileage_adjustment = -((mileage - expected_mileage) / 10000) * random.uniform(0.012, 0.021)
                condition_adjustment = CONDITIONS[condition] - 1
                channel_adjustment = {"physical auction": 0.005, "online auction": -0.006, "dealer-to-dealer": 0.012, "fleet lane": -0.014}[channel]
                retention = max(0.38, min(0.91, base_retention + mileage_adjustment + condition_adjustment + channel_adjustment + (REGIONS[region] - 1) + (demand_index - 1) * 0.055))
                wholesale_value = dollars(msrp * retention)
                retail_ask = dollars(wholesale_value * random.uniform(1.07, 1.19))
                price_to_market = max(0.86, min(1.18, random.gauss(1.0, 0.055) + (demand_index - 1) * 0.04))
                residual_estimate = dollars(msrp * max(0.36, min(0.88, segment_meta["retention"] - age * 0.055 + mileage_adjustment + condition_adjustment * 0.85 + (REGIONS[region] - 1))))
                valuation_gap = wholesale_value - residual_estimate
                option_completeness = max(58, min(100, int(random.gauss(88, 10))))
                trim_confidence = max(52, min(100, int(random.gauss(90, 12))))
                mileage_confidence = max(58, min(100, int(random.gauss(92, 8))))
                history_confidence = max(55, min(100, int(random.gauss(86, 14))))
                quality_score = round((option_completeness * 0.25 + trim_confidence * 0.3 + mileage_confidence * 0.25 + history_confidence * 0.2), 1)
                review_priority = round(
                    abs(valuation_gap) / 950
                    + max(0, 1.02 - auction_sale_rate) * 42
                    + max(0, 100 - quality_score) * 0.55
                    + max(0, price_to_market - 1.02) * 65
                    + max(0, days_supply - 55) * 0.45,
                    1,
                )
                flags = []
                if quality_score < 78:
                    flags.append("source validation")
                if abs(valuation_gap) > 2600:
                    flags.append("valuation variance")
                if mileage > expected_mileage * 1.28:
                    flags.append("mileage high")
                if condition in ["Rough", "Structural disclosure"]:
                    flags.append("condition review")
                if auction_sale_rate < 0.48:
                    flags.append("auction softness")
                if price_to_market > 1.06:
                    flags.append("above market ask")
                if not flags:
                    flags.append("monitor")
                if "source validation" in flags or "condition review" in flags:
                    analyst_action = "Verify vehicle attributes before publishing value"
                elif "valuation variance" in flags:
                    analyst_action = "Review comparable set and residual assumptions"
                elif "auction softness" in flags:
                    analyst_action = "Watch conversion trend before changing guide value"
                elif "above market ask" in flags:
                    analyst_action = "Check retail ask against similar regional listings"
                else:
                    analyst_action = "Keep in weekly market monitor"
                vehicles.append(
                    {
                        "vehicle_id": f"VIN{vehicle_index:03d}",
                        "year": year,
                        "make": make,
                        "model": model,
                        "trim": trim,
                        "segment": segment_meta["segment"],
                        "region": region,
                        "channel": channel,
                        "mileage": mileage,
                        "condition": condition,
                        "msrp": msrp,
                        "wholesale_value": wholesale_value,
                        "retail_ask": retail_ask,
                        "residual_estimate": residual_estimate,
                        "valuation_gap": valuation_gap,
                        "retention_pct": pct(retention),
                        "price_to_market": round(price_to_market, 3),
                        "auction_sale_rate": pct(auction_sale_rate),
                        "days_supply": days_supply,
                        "demand_index": round(demand_index, 3),
                        "quality_score": quality_score,
                        "flags": "; ".join(flags),
                        "analyst_action": analyst_action,
                        "review_priority": review_priority,
                    }
                )
                vehicle_index += 1
    return vehicles


def generate_market_trends(vehicles):
    rows = []
    for segment in sorted({vehicle["segment"] for vehicle in vehicles}):
        segment_vehicles = [vehicle for vehicle in vehicles if vehicle["segment"] == segment]
        base_retention = sum(float(vehicle["retention_pct"]) for vehicle in segment_vehicles) / len(segment_vehicles)
        base_sale_rate = sum(float(vehicle["auction_sale_rate"]) for vehicle in segment_vehicles) / len(segment_vehicles)
        base_days_supply = sum(int(vehicle["days_supply"]) for vehicle in segment_vehicles) / len(segment_vehicles)
        for month_index, month in enumerate(["2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06"]):
            seasonality = math.sin(month_index / 5 * math.pi) * 1.8
            rows.append(
                {
                    "month": month,
                    "segment": segment,
                    "retention_pct": round(base_retention + seasonality + random.gauss(0, 0.8), 1),
                    "auction_sale_rate": round(max(38, min(82, base_sale_rate + seasonality * 0.65 + random.gauss(0, 1.6))), 1),
                    "days_supply": round(max(18, base_days_supply - seasonality * 2.7 + random.gauss(0, 3.2)), 1),
                    "avg_price_to_market": round(sum(float(v["price_to_market"]) for v in segment_vehicles) / len(segment_vehicles) + random.gauss(0, 0.013), 3),
                    "analyst_note": "seasonal lift" if seasonality > 1.0 else "baseline watch",
                }
            )
    return rows


def generate_quality_checks(vehicles):
    rows = []
    issue_types = [
        ("trim decode mismatch", "Compare decoded VIN trim against listing title and option package"),
        ("missing option package", "Request option detail before pricing premium trim"),
        ("mileage anomaly", "Validate odometer against auction run sheet and history record"),
        ("condition grade conflict", "Review photos and sale announcement before using condition adjustment"),
        ("regional price outlier", "Check comparable units in adjacent regions"),
        ("duplicate listing", "Confirm whether auction and retail records point to the same unit"),
    ]
    for index in range(1, 121):
        vehicle = random.choice(vehicles)
        issue, next_step = random.choice(issue_types)
        severity = random.choices(["High", "Medium", "Low"], weights=[18, 54, 28])[0]
        rows.append(
            {
                "check_id": f"DQ{index:03d}",
                "vehicle_id": vehicle["vehicle_id"],
                "issue_type": issue,
                "severity": severity,
                "source_system": random.choice(["auction feed", "retail listing scrape", "VIN decode", "vehicle history feed"]),
                "quality_score": vehicle["quality_score"],
                "next_step": next_step,
            }
        )
    return rows


def generate_auction_observations(vehicles):
    rows = []
    for index in range(1, 161):
        vehicle = random.choice(vehicles)
        hammer_delta = random.gauss(0, 1800)
        observed_value = dollars(int(vehicle["wholesale_value"]) + hammer_delta)
        rows.append(
            {
                "observation_id": f"AUC{index:03d}",
                "observation_date": f"2026-0{random.randint(1, 6)}-{random.randint(1, 28):02d}",
                "vehicle_id": vehicle["vehicle_id"],
                "lane": random.choice(["dealer consignment", "fleet", "rental", "off-lease", "repo"]),
                "channel": vehicle["channel"],
                "run_count": random.randint(8, 48),
                "sold_count": random.randint(3, 39),
                "observed_wholesale": observed_value,
                "guide_wholesale": vehicle["wholesale_value"],
                "variance_to_guide": observed_value - int(vehicle["wholesale_value"]),
                "note": random.choice(
                    [
                        "bidding cooled after high-mileage announcements",
                        "clean units drew stronger conversion than rough units",
                        "late-model SUVs carried premium bids",
                        "online lane showed wider price dispersion",
                        "dealer-to-dealer activity supported retail asks",
                    ]
                ),
            }
        )
    return rows


def build_outputs(vehicles, market_trends, quality_checks, auction_observations):
    quality_by_vehicle = defaultdict(list)
    for check in quality_checks:
        quality_by_vehicle[check["vehicle_id"]].append(check)

    auction_by_vehicle = defaultdict(list)
    for observation in auction_observations:
        auction_by_vehicle[observation["vehicle_id"]].append(observation)

    priority_rows = []
    for vehicle in vehicles:
        high_quality_issues = sum(1 for row in quality_by_vehicle[vehicle["vehicle_id"]] if row["severity"] == "High")
        auction_variance = 0
        if auction_by_vehicle[vehicle["vehicle_id"]]:
            auction_variance = sum(row["variance_to_guide"] for row in auction_by_vehicle[vehicle["vehicle_id"]]) / len(auction_by_vehicle[vehicle["vehicle_id"]])
        queue_score = round(float(vehicle["review_priority"]) + high_quality_issues * 7 + abs(auction_variance) / 1200, 1)
        priority_rows.append(
            {
                **vehicle,
                "high_quality_issues": high_quality_issues,
                "avg_auction_variance": round(auction_variance, 1),
                "queue_score": queue_score,
            }
        )
    priority_rows.sort(key=lambda row: row["queue_score"], reverse=True)

    segment_summary = []
    for segment in sorted({vehicle["segment"] for vehicle in vehicles}):
        segment_vehicles = [vehicle for vehicle in vehicles if vehicle["segment"] == segment]
        segment_summary.append(
            {
                "segment": segment,
                "vehicle_count": len(segment_vehicles),
                "avg_retention_pct": round(sum(float(vehicle["retention_pct"]) for vehicle in segment_vehicles) / len(segment_vehicles), 1),
                "avg_sale_rate": round(sum(float(vehicle["auction_sale_rate"]) for vehicle in segment_vehicles) / len(segment_vehicles), 1),
                "avg_days_supply": round(sum(int(vehicle["days_supply"]) for vehicle in segment_vehicles) / len(segment_vehicles), 1),
                "avg_quality_score": round(sum(float(vehicle["quality_score"]) for vehicle in segment_vehicles) / len(segment_vehicles), 1),
                "above_market_count": sum(1 for vehicle in segment_vehicles if float(vehicle["price_to_market"]) > 1.05),
            }
        )

    summary = {
        "vehicle_count": len(vehicles),
        "market_months": len({row["month"] for row in market_trends}),
        "quality_checks": len(quality_checks),
        "auction_observations": len(auction_observations),
        "avg_retention_pct": round(sum(float(vehicle["retention_pct"]) for vehicle in vehicles) / len(vehicles), 1),
        "avg_sale_rate": round(sum(float(vehicle["auction_sale_rate"]) for vehicle in vehicles) / len(vehicles), 1),
        "avg_quality_score": round(sum(float(vehicle["quality_score"]) for vehicle in vehicles) / len(vehicles), 1),
        "top_vehicle": priority_rows[0]["vehicle_id"],
        "top_vehicle_label": f"{priority_rows[0]['year']} {priority_rows[0]['make']} {priority_rows[0]['model']}",
        "top_queue_score": priority_rows[0]["queue_score"],
        "highest_risk_segment": max(segment_summary, key=lambda row: row["above_market_count"] + (100 - row["avg_quality_score"]) / 10)["segment"],
    }

    return priority_rows, segment_summary, summary


def write_analysis_docs(summary, priority_rows, segment_summary):
    top = priority_rows[0]
    ANALYSIS.mkdir(exist_ok=True)
    (ANALYSIS / "analysis_plan.md").write_text(
        "# Analysis Plan\n\n"
        "1. Build a vehicle-level market file with year, make, model, trim, mileage, condition, region, auction channel, MSRP, wholesale value, retail ask, and source quality fields.\n"
        "2. Estimate transparent residual value using age, mileage, condition, region, channel, and demand adjustments.\n"
        "3. Compare observed wholesale and retail signals against the modeled residual estimate and price-to-market ratio.\n"
        "4. Rank records for analyst review when valuation variance, auction softness, above-market ask, or source quality issues appear.\n"
        "5. Summarize segment trends, auction observations, and data quality exceptions into a report-ready workbench.\n",
        encoding="utf-8",
    )
    (ANALYSIS / "executive_findings.md").write_text(
        "# Executive Findings\n\n"
        "## What I analyzed\n\n"
        f"I generated {summary['vehicle_count']} synthetic vehicle records, {summary['auction_observations']} auction observations, and {summary['quality_checks']} data quality checks for a used-vehicle pricing analyst workflow.\n\n"
        "## Findings\n\n"
        f"- The highest-priority vehicle is {top['vehicle_id']}, a {top['year']} {top['make']} {top['model']} {top['trim']}, with a queue score of {top['queue_score']}.\n"
        f"- The portfolio average retention is {summary['avg_retention_pct']} percent, while the average auction sale rate is {summary['avg_sale_rate']} percent.\n"
        f"- {summary['highest_risk_segment']} carries the clearest review signal because quality, price-to-market, or conversion indicators show analyst attention is needed.\n"
        f"- The average data quality score is {summary['avg_quality_score']}, which makes source validation visible before a value is published.\n\n"
        "## Recommendation\n\n"
        "Use the pricing review queue to decide which vehicles need attribute validation, comparable-set review, or auction trend monitoring before the next market readout.\n",
        encoding="utf-8",
    )
    (ANALYSIS / "sql_checks.sql").write_text(
        "-- Used vehicle pricing analyst checks\n\n"
        "-- 1. Segment trend and auction conversion watch.\n"
        "select\n"
        "  segment,\n"
        "  avg(retention_pct) as avg_retention_pct,\n"
        "  avg(auction_sale_rate) as avg_auction_sale_rate,\n"
        "  avg(days_supply) as avg_days_supply\n"
        "from vehicle_market_records\n"
        "group by 1\n"
        "order by avg_auction_sale_rate asc;\n\n"
        "-- 2. Vehicle records where published value may need review.\n"
        "select\n"
        "  vehicle_id,\n"
        "  year,\n"
        "  make,\n"
        "  model,\n"
        "  region,\n"
        "  valuation_gap,\n"
        "  price_to_market,\n"
        "  quality_score,\n"
        "  analyst_action\n"
        "from pricing_review_queue\n"
        "where abs(valuation_gap) > 2500\n"
        "   or price_to_market > 1.06\n"
        "   or quality_score < 78\n"
        "order by queue_score desc;\n\n"
        "-- 3. Data quality exceptions by source system.\n"
        "select\n"
        "  source_system,\n"
        "  issue_type,\n"
        "  count(*) as issue_count\n"
        "from data_quality_checks\n"
        "group by 1, 2\n"
        "order by issue_count desc;\n",
        encoding="utf-8",
    )


def main():
    DATA.mkdir(exist_ok=True)
    OUTPUTS.mkdir(parents=True, exist_ok=True)

    vehicles = generate_vehicles()
    market_trends = generate_market_trends(vehicles)
    quality_checks = generate_quality_checks(vehicles)
    auction_observations = generate_auction_observations(vehicles)
    priority_rows, segment_summary, summary = build_outputs(vehicles, market_trends, quality_checks, auction_observations)

    write_csv(DATA / "vehicle_market_records.csv", vehicles, list(vehicles[0].keys()))
    write_csv(DATA / "market_trends.csv", market_trends, list(market_trends[0].keys()))
    write_csv(DATA / "data_quality_checks.csv", quality_checks, list(quality_checks[0].keys()))
    write_csv(DATA / "auction_observations.csv", auction_observations, list(auction_observations[0].keys()))
    write_csv(OUTPUTS / "pricing_review_queue.csv", priority_rows, list(priority_rows[0].keys()))
    write_csv(OUTPUTS / "segment_market_summary.csv", segment_summary, list(segment_summary[0].keys()))

    app_payload = {
        "summary": summary,
        "vehicles": vehicles,
        "market_trends": market_trends,
        "quality_checks": quality_checks,
        "auction_observations": auction_observations,
        "priority_queue": priority_rows,
        "segment_summary": segment_summary,
    }
    (OUTPUTS / "app_payload.json").write_text(json.dumps(app_payload, indent=2), encoding="utf-8")
    (OUTPUTS / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    write_analysis_docs(summary, priority_rows, segment_summary)

    print(f"Generated {summary['vehicle_count']} vehicle records")
    print(f"Top review item: {summary['top_vehicle']} with queue score {summary['top_queue_score']}")
    print(f"Average retention: {summary['avg_retention_pct']} percent")
    print(f"Average sale rate: {summary['avg_sale_rate']} percent")


if __name__ == "__main__":
    main()
