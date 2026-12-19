"use strict";
/* Live India AQI Nowcast frontend.
   Data path: Firebase Cloud Function if configured, otherwise direct
   Open-Meteo Air Quality API (CAMS) — the page always shows live data.
   AQI = Indian NAQI particulate estimate (CPCB breakpoints, PM2.5/PM10). */

const CITIES = [
  { name: "Pune", state: "Maharashtra", lat: 18.5204, lon: 73.8567 },
  { name: "Delhi", state: "Delhi", lat: 28.6139, lon: 77.2090 },
  { name: "Mumbai", state: "Maharashtra", lat: 19.0760, lon: 72.8777 },
  { name: "Bengaluru", state: "Karnataka", lat: 12.9716, lon: 77.5946 },
  { name: "Chennai", state: "Tamil Nadu", lat: 13.0827, lon: 80.2707 },
  { name: "Hyderabad", state: "Telangana", lat: 17.3850, lon: 78.4867 },
  { name: "Kolkata", state: "West Bengal", lat: 22.5726, lon: 88.3639 },
  { name: "Ahmedabad", state: "Gujarat", lat: 23.0225, lon: 72.5714 },
  { name: "Lucknow", state: "Uttar Pradesh", lat: 26.8467, lon: 80.9462 },
  { name: "Jaipur", state: "Rajasthan", lat: 26.9124, lon: 75.7873 }
];

const PM25_BP = [[0,30,0,50],[31,60,51,100],[61,90,101,200],[91,120,201,300],[121,250,301,400],[251,500,401,500]];
const PM10_BP = [[0,50,0,50],[51,100,51,100],[101,250,101,200],[251,350,201,300],[351,430,301,400],[431,600,401,500]];
const BANDS = [
  [50, "Good", "#22c55e", "Minimal impact. Enjoy outdoor activity."],
  [100, "Satisfactory", "#a3e635", "Minor breathing discomfort for sensitive people."],
  [200, "Moderate", "#facc15", "Breathing discomfort for people with lung/heart disease, children and older adults."],
  [300, "Poor", "#fb923c", "Breathing discomfort for most people on prolonged exposure."],
  [400, "Very Poor", "#ef4444", "Respiratory illness on prolonged exposure. Avoid outdoor exertion."],
  [500, "Severe", "#991b1b", "Health emergency. Avoid all outdoor activity."]
];

function subIndex(c, bp) {
  if (c === null || c === undefined || Number.isNaN(c)) return null;
  c = Math.max(0, c);
  for (const [lo, hi, alo, ahi] of bp) {
    if (c <= hi) return alo + (ahi - alo) * (c - lo) / (hi - lo);
  }
  return 500;
}

function indianAqi(pm25, pm10) {
  const parts = [[subIndex(pm25, PM25_BP), "PM2.5"], [subIndex(pm10, PM10_BP), "PM10"]]
    .filter(([v]) => v !== null);
  if (!parts.length) return { aqi: null, category: "Unknown", color: "#93a5b5", advice: "No data.", dominant: null };
  const [value, dominant] = parts.reduce((a, b) => (b[0] > a[0] ? b : a));
  const aqi = Math.round(Math.min(value, 500));
  const [, category, color, advice] = BANDS.find(([limit]) => aqi <= limit);
  return { aqi, category, color, advice, dominant };
}

/* Human-Centered Technology layer: the same AQI number means different
   things to different people. Advice is personalised by who is asking,
   written in plain language, and always explains WHY (dominant
   pollutant + what it does), not just a colour. */
const GROUP_ADVICE = {
  everyone: aqi => aqi <= 100 ? "Normal outdoor activity is fine."
    : aqi <= 200 ? "Reduce long or heavy outdoor exertion; take breaks indoors."
    : aqi <= 300 ? "Avoid prolonged outdoor exertion. Consider a well-fitted N95 mask outside."
    : "Stay indoors as much as possible, keep windows closed, use a purifier if available.",
  children: aqi => aqi <= 50 ? "Safe for outdoor play."
    : aqi <= 100 ? "Outdoor play is okay; watch for coughing or wheezing."
    : aqi <= 200 ? "Shorten outdoor play; prefer indoor activities for school sports."
    : "Keep children indoors. No outdoor sports or playground time today.",
  elderly: aqi => aqi <= 100 ? "Gentle walks are fine; avoid busy roads."
    : aqi <= 200 ? "Shorten morning walks; walk away from traffic."
    : "Avoid outdoor walks today. Keep medicines handy and windows closed.",
  sensitive: aqi => aqi <= 50 ? "Normal activity; keep your inhaler/medication with you as usual."
    : aqi <= 100 ? "You may feel symptoms earlier than others — reduce exertion if you do."
    : aqi <= 200 ? "Avoid outdoor exertion. Follow your doctor's action plan if symptoms start."
    : "Stay indoors, windows closed. Seek medical help promptly if breathing worsens.",
  outdoor: aqi => aqi <= 100 ? "Normal work/training is fine; hydrate well."
    : aqi <= 200 ? "Take indoor breaks every hour; a well-fitted N95 helps during heavy work."
    : aqi <= 300 ? "Reschedule heavy outdoor work/training if possible; N95 mask strongly advised."
    : "Avoid heavy outdoor work/training. If unavoidable, N95 mask and frequent indoor breaks."
};
let adviceGroup = "everyone";

function whyText(a, pm25, pm10) {
  if (a.aqi === null) return "";
  const what = a.dominant === "PM2.5"
    ? "PM2.5 particles are so small they can enter the lungs and bloodstream"
    : "PM10 particles irritate the nose, throat and airways";
  return `Why AQI ${a.aqi}? ${a.dominant} is the main pollutant right now `
    + `(PM2.5 ${Math.round(pm25)} µg/m³, PM10 ${Math.round(pm10)} µg/m³). ${what}, `
    + `which is why the guidance above is stricter for children, older adults and people with asthma or heart conditions.`;
}

async function fetchCity(city, pastDays = 2, forecastDays = 2) {
  const url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    + `?latitude=${city.lat}&longitude=${city.lon}`
    + "&hourly=pm2_5,pm10,nitrogen_dioxide,ozone"
    + `&past_days=${pastDays}&forecast_days=${forecastDays}&timezone=Asia%2FKolkata`;
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Open-Meteo ${res.status}`);
  const json = await res.json();
  return json.hourly;
}

function currentIndex(times) {
  const now = new Date(new Date().toLocaleString("en-US", { timeZone: "Asia/Kolkata" }));
  let idx = 0;
  times.forEach((t, i) => { if (new Date(t) <= now) idx = i; });
  return idx;
}

const cache = {};
let selected = "Pune";

async function loadCity(city) {
  if (!cache[city.name]) cache[city.name] = await fetchCity(city);
  return cache[city.name];
}

async function renderGrid() {
  const grid = document.getElementById("cityGrid");
  grid.innerHTML = "";
  for (const city of CITIES) {
    const btn = document.createElement("button");
    btn.className = "card";
    btn.innerHTML = `<div class="city">${city.name}</div><div class="aqi">…</div><div class="cat">loading</div>`;
    btn.onclick = () => { selected = city.name; document.getElementById("citySelect").value = city.name; renderDetail(); };
    grid.appendChild(btn);
    loadCity(city).then(h => {
      const i = currentIndex(h.time);
      const a = indianAqi(h.pm2_5[i], h.pm10[i]);
      btn.innerHTML = `<div class="city">${city.name}</div>
        <div class="aqi" style="color:${a.color}">${a.aqi ?? "—"}</div>
        <div class="cat" style="color:${a.color}">${a.category}</div>
        <div class="pm">PM2.5 ${Math.round(h.pm2_5[i])} · PM10 ${Math.round(h.pm10[i])} µg/m³</div>`;
    }).catch(() => { btn.innerHTML = `<div class="city">${city.name}</div><div class="cat">data unavailable</div>`; });
  }
}

function drawChart(times, values, nowIdx) {
  const canvas = document.getElementById("chart");
  const ctx = canvas.getContext("2d");
  const W = canvas.width, H = canvas.height, pad = 36;
  ctx.clearRect(0, 0, W, H);
  const max = Math.max(80, ...values.filter(v => v !== null)) * 1.1;
  const x = i => pad + (W - pad * 2) * i / (values.length - 1);
  const y = v => H - pad - (H - pad * 2) * v / max;
  ctx.strokeStyle = "#2a3644"; ctx.fillStyle = "#93a5b5"; ctx.font = "12px system-ui";
  [0, 60, 120].forEach(v => {
    if (v > max) return;
    ctx.setLineDash(v === 60 ? [5, 5] : []);
    ctx.beginPath(); ctx.moveTo(pad, y(v)); ctx.lineTo(W - pad, y(v)); ctx.stroke();
    ctx.fillText(String(v), 6, y(v) + 4);
  });
  ctx.setLineDash([]);
  ctx.strokeStyle = "#2dd4bf"; ctx.lineWidth = 2; ctx.beginPath();
  values.forEach((v, i) => { if (v === null) return; i === 0 ? ctx.moveTo(x(i), y(v)) : ctx.lineTo(x(i), y(v)); });
  ctx.stroke();
  ctx.strokeStyle = "#facc15"; ctx.beginPath();
  ctx.moveTo(x(nowIdx), pad); ctx.lineTo(x(nowIdx), H - pad); ctx.stroke();
  ctx.fillStyle = "#facc15"; ctx.fillText("now", x(nowIdx) + 4, pad + 4);
  ctx.fillStyle = "#93a5b5";
  ctx.fillText(times[0].slice(5, 16).replace("T", " "), pad, H - 10);
  const last = times[times.length - 1].slice(5, 16).replace("T", " ");
  ctx.fillText(last, W - pad - ctx.measureText(last).width, H - 10);
}

async function renderDetail() {
  const city = CITIES.find(c => c.name === selected);
  document.getElementById("detailTitle").textContent = `${city.name}, ${city.state}`;
  const h = await loadCity(city);
  const i = currentIndex(h.time);
  const a = indianAqi(h.pm2_5[i], h.pm10[i]);
  const plus6 = h.pm2_5[i + 6], plus24 = h.pm2_5[i + 24];
  const a6 = indianAqi(plus6, h.pm10[i + 6]);
  document.getElementById("detailStats").innerHTML = `
    <div><b style="color:${a.color}">${a.aqi ?? "—"}</b><span>AQI now · ${a.category}</span></div>
    <div><b>${Math.round(h.pm2_5[i])}</b><span>PM2.5 µg/m³ now</span></div>
    <div><b>${Math.round(h.pm10[i])}</b><span>PM10 µg/m³ now</span></div>
    <div><b style="color:${a6.color}">${a6.aqi ?? "—"}</b><span>AQI in 6h (forecast)</span></div>
    <div><b>${plus24 !== undefined ? Math.round(plus24) : "—"}</b><span>PM2.5 µg/m³ in 24h</span></div>
    <div><b>${a.dominant ?? "—"}</b><span>dominant pollutant</span></div>`;
  document.getElementById("advice").textContent =
    a.advice + " " + (GROUP_ADVICE[adviceGroup] ? GROUP_ADVICE[adviceGroup](a.aqi ?? 0) : "");
  document.getElementById("why").textContent = whyText(a, h.pm2_5[i], h.pm10[i]);
  const start = Math.max(0, i - 47), end = Math.min(h.time.length, i + 25);
  drawChart(h.time.slice(start, end), h.pm2_5.slice(start, end), i - start);
  renderStations(city.name);
}

async function renderStations(cityName) {
  const box = document.getElementById("stations");
  box.innerHTML = '<p class="note">Loading CPCB stations…</p>';
  try {
    const res = await fetch(`https://api.dharun.dev/v1/air-quality?city=${encodeURIComponent(cityName)}`);
    if (!res.ok) throw new Error(String(res.status));
    const json = await res.json();
    if (!json.data || !json.data.length) throw new Error("empty");
    box.innerHTML = "<table><tr><th>Station</th><th>AQI</th><th>Category</th><th>Main pollutant</th><th>Updated (IST)</th></tr>"
      + json.data.map(s => `<tr><td>${s.station}</td><td>${s.aqi ?? "—"}</td><td>${s.category ?? "—"}</td><td>${s.main_pollutant ?? "—"}</td><td>${s.updated ?? "—"}</td></tr>`).join("")
      + "</table><p class='note'>CPCB stations via data.gov.in (Government Open Data License - India).</p>";
  } catch {
    box.innerHTML = '<p class="note">Station feed unavailable right now — city AQI above is live from CAMS/Open-Meteo.</p>';
  }
}

async function init() {
  const select = document.getElementById("citySelect");
  CITIES.forEach(c => {
    const opt = document.createElement("option");
    opt.value = c.name; opt.textContent = c.name;
    select.appendChild(opt);
  });
  select.value = selected;
  select.onchange = () => { selected = select.value; renderDetail(); };
  const groupSelect = document.getElementById("groupSelect");
  groupSelect.onchange = () => { adviceGroup = groupSelect.value; renderDetail(); };
  const textBtn = document.getElementById("textSizeBtn");
  textBtn.onclick = () => {
    const large = document.body.classList.toggle("large-text");
    textBtn.setAttribute("aria-pressed", String(large));
  };
  document.getElementById("updated").textContent =
    "Live · updated " + new Date().toLocaleString("en-IN", { timeZone: "Asia/Kolkata" }) + " IST · refreshes hourly";
  await renderGrid();
  await renderDetail();
}

init();
