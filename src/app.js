const state = {
  payload: null,
  segment: "All",
  region: "All",
  selectedVehicleId: null,
};

const money = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

function byId(id) {
  return document.getElementById(id);
}

function average(rows, key) {
  if (!rows.length) return 0;
  return rows.reduce((sum, row) => sum + Number(row[key]), 0) / rows.length;
}

function filteredVehicles() {
  return state.payload.vehicles.filter((vehicle) => {
    const segmentOk = state.segment === "All" || vehicle.segment === state.segment;
    const regionOk = state.region === "All" || vehicle.region === state.region;
    return segmentOk && regionOk;
  });
}

function filteredQueue() {
  const vehicleIds = new Set(filteredVehicles().map((vehicle) => vehicle.vehicle_id));
  return state.payload.priority_queue.filter((vehicle) => vehicleIds.has(vehicle.vehicle_id));
}

function setOptions(select, values) {
  select.innerHTML = "";
  ["All", ...values].forEach((value) => {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = value;
    select.append(option);
  });
}

function renderSummary() {
  const summary = state.payload.summary;
  byId("summaryPanel").innerHTML = `
    <div>
      <span>Vehicle records</span>
      <strong>${summary.vehicle_count}</strong>
    </div>
    <div>
      <span>Auction observations</span>
      <strong>${summary.auction_observations}</strong>
    </div>
    <div>
      <span>Quality checks</span>
      <strong>${summary.quality_checks}</strong>
    </div>
    <div>
      <span>Top review item</span>
      <strong>${summary.top_vehicle}</strong>
    </div>
  `;
}

function renderMetrics() {
  const vehicles = filteredVehicles();
  const queue = filteredQueue();
  const flagged = vehicles.filter((vehicle) => vehicle.flags !== "monitor").length;
  const highPriority = queue.filter((vehicle) => Number(vehicle.queue_score) >= 35).length;
  const metrics = [
    ["Average retention", `${average(vehicles, "retention_pct").toFixed(1)}%`, "MSRP retention"],
    ["Auction sale rate", `${average(vehicles, "auction_sale_rate").toFixed(1)}%`, "modeled conversion"],
    ["Data quality", `${average(vehicles, "quality_score").toFixed(1)}`, "source confidence"],
    ["Review load", `${highPriority}/${flagged}`, "high priority of flagged"],
  ];
  byId("metricGrid").innerHTML = metrics
    .map(([label, value, note]) => `
      <article class="metric">
        <span>${label}</span>
        <strong>${value}</strong>
        <em>${note}</em>
      </article>
    `)
    .join("");
}

function renderSegmentBars() {
  const vehicles = filteredVehicles();
  const groups = new Map();
  vehicles.forEach((vehicle) => {
    if (!groups.has(vehicle.segment)) groups.set(vehicle.segment, []);
    groups.get(vehicle.segment).push(vehicle);
  });
  const rows = [...groups.entries()]
    .map(([segment, group]) => ({
      segment,
      retention: average(group, "retention_pct"),
      quality: average(group, "quality_score"),
      saleRate: average(group, "auction_sale_rate"),
      aboveMarket: group.filter((vehicle) => Number(vehicle.price_to_market) > 1.05).length,
    }))
    .sort((a, b) => b.aboveMarket - a.aboveMarket || a.quality - b.quality);

  byId("trendLabel").textContent = `${rows.length} segments`;
  byId("segmentBars").innerHTML = rows
    .map((row) => `
      <div class="bar-row">
        <div class="bar-copy">
          <b>${row.segment}</b>
          <span>${row.aboveMarket} above-market units, ${row.saleRate.toFixed(1)}% sale rate</span>
        </div>
        <div class="bar-track" aria-hidden="true">
          <i style="width:${Math.max(12, Math.min(96, row.retention))}%"></i>
        </div>
        <strong>${row.retention.toFixed(1)}%</strong>
      </div>
    `)
    .join("");
}

function renderTrendTable() {
  const latestMonth = state.payload.market_trends
    .map((row) => row.month)
    .sort()
    .at(-1);
  const rows = state.payload.market_trends
    .filter((row) => row.month === latestMonth)
    .filter((row) => state.segment === "All" || row.segment === state.segment)
    .sort((a, b) => Number(a.auction_sale_rate) - Number(b.auction_sale_rate));
  byId("trendTable").innerHTML = rows
    .map((row) => `
      <tr>
        <td>${row.segment}</td>
        <td>${row.retention_pct}%</td>
        <td>${row.auction_sale_rate}%</td>
        <td>${row.days_supply}</td>
      </tr>
    `)
    .join("");
}

function vehicleLabel(vehicle) {
  return `${vehicle.year} ${vehicle.make} ${vehicle.model}`;
}

function renderQueue() {
  const queue = filteredQueue().slice(0, 14);
  byId("queueCount").textContent = `${queue.length} shown`;
  if (!queue.some((vehicle) => vehicle.vehicle_id === state.selectedVehicleId)) {
    state.selectedVehicleId = queue[0]?.vehicle_id || null;
  }
  byId("queueList").innerHTML = queue
    .map((vehicle) => `
      <button class="queue-item ${vehicle.vehicle_id === state.selectedVehicleId ? "active" : ""}" type="button" data-vehicle="${vehicle.vehicle_id}">
        <span>
          <b>${vehicleLabel(vehicle)}</b>
          <em>${vehicle.region} ${vehicle.segment}</em>
        </span>
        <strong>${vehicle.queue_score}</strong>
      </button>
    `)
    .join("");

  document.querySelectorAll(".queue-item").forEach((button) => {
    button.addEventListener("click", () => {
      state.selectedVehicleId = button.dataset.vehicle;
      renderQueue();
      renderVehicleDetail();
    });
  });
  renderVehicleDetail();
}

function renderVehicleDetail() {
  const vehicle = state.payload.priority_queue.find((row) => row.vehicle_id === state.selectedVehicleId);
  if (!vehicle) {
    byId("vehicleDetail").innerHTML = "<p>No vehicle selected.</p>";
    return;
  }
  const gapClass = Number(vehicle.valuation_gap) >= 0 ? "positive" : "negative";
  byId("vehicleDetail").innerHTML = `
    <div class="panel-head">
      <h3>${vehicleLabel(vehicle)}</h3>
      <span>${vehicle.vehicle_id}</span>
    </div>
    <div class="detail-grid">
      <div><span>Trim</span><strong>${vehicle.trim}</strong></div>
      <div><span>Mileage</span><strong>${Number(vehicle.mileage).toLocaleString()}</strong></div>
      <div><span>Condition</span><strong>${vehicle.condition}</strong></div>
      <div><span>Channel</span><strong>${vehicle.channel}</strong></div>
      <div><span>Wholesale</span><strong>${money.format(vehicle.wholesale_value)}</strong></div>
      <div><span>Retail ask</span><strong>${money.format(vehicle.retail_ask)}</strong></div>
      <div><span>Residual estimate</span><strong>${money.format(vehicle.residual_estimate)}</strong></div>
      <div><span>Valuation gap</span><strong class="${gapClass}">${money.format(vehicle.valuation_gap)}</strong></div>
    </div>
    <dl class="signal-list">
      <div><dt>Flags</dt><dd>${vehicle.flags}</dd></div>
      <div><dt>Analyst action</dt><dd>${vehicle.analyst_action}</dd></div>
      <div><dt>Queue score</dt><dd>${vehicle.queue_score}</dd></div>
    </dl>
  `;
}

function renderQuality() {
  const vehicles = filteredVehicles();
  const vehicleIds = new Set(vehicles.map((vehicle) => vehicle.vehicle_id));
  const checks = state.payload.quality_checks.filter((check) => vehicleIds.has(check.vehicle_id));
  const issues = new Map();
  checks.forEach((check) => {
    const key = `${check.issue_type}|${check.source_system}`;
    const current = issues.get(key) || { issue: check.issue_type, source: check.source_system, count: 0, high: 0, next: check.next_step };
    current.count += 1;
    if (check.severity === "High") current.high += 1;
    issues.set(key, current);
  });
  const rows = [...issues.values()].sort((a, b) => b.high - a.high || b.count - a.count).slice(0, 9);
  byId("qualityCount").textContent = `${checks.length} checks`;
  byId("qualityList").innerHTML = rows
    .map((row) => `
      <article class="issue-row">
        <b>${row.issue}</b>
        <span>${row.source}</span>
        <strong>${row.count} total, ${row.high} high</strong>
        <p>${row.next}</p>
      </article>
    `)
    .join("");
}

function renderAuctions() {
  const vehicles = filteredVehicles();
  const vehicleIds = new Set(vehicles.map((vehicle) => vehicle.vehicle_id));
  const rows = state.payload.auction_observations
    .filter((row) => vehicleIds.has(row.vehicle_id))
    .sort((a, b) => Math.abs(Number(b.variance_to_guide)) - Math.abs(Number(a.variance_to_guide)))
    .slice(0, 9);
  byId("auctionCount").textContent = `${rows.length} notable`;
  byId("auctionList").innerHTML = rows
    .map((row) => `
      <article class="auction-row">
        <div>
          <b>${row.vehicle_id}</b>
          <span>${row.lane} via ${row.channel}</span>
        </div>
        <strong>${money.format(row.variance_to_guide)}</strong>
        <p>${row.note}</p>
      </article>
    `)
    .join("");
}

function renderAll() {
  renderSummary();
  renderMetrics();
  renderSegmentBars();
  renderTrendTable();
  renderQueue();
  renderQuality();
  renderAuctions();
}

function initTabs() {
  document.querySelectorAll(".tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach((item) => item.classList.remove("active"));
      document.querySelectorAll(".view").forEach((view) => view.classList.remove("active"));
      tab.classList.add("active");
      byId(tab.dataset.view).classList.add("active");
    });
  });
}

function initFilters() {
  const segments = [...new Set(state.payload.vehicles.map((vehicle) => vehicle.segment))].sort();
  const regions = [...new Set(state.payload.vehicles.map((vehicle) => vehicle.region))].sort();
  setOptions(byId("segmentFilter"), segments);
  setOptions(byId("regionFilter"), regions);
  byId("segmentFilter").addEventListener("change", (event) => {
    state.segment = event.target.value;
    state.selectedVehicleId = null;
    renderAll();
  });
  byId("regionFilter").addEventListener("change", (event) => {
    state.region = event.target.value;
    state.selectedVehicleId = null;
    renderAll();
  });
}

async function start() {
  const response = await fetch("analysis/outputs/app_payload.json");
  state.payload = await response.json();
  initTabs();
  initFilters();
  renderAll();
}

start();
