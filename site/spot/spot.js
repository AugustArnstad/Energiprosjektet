/* Spot price chart on the landing page. Data: window.SPOT, written by site/_spot.py.
   Three controls drive one chart: areas (toggle), period, unit. Events sit in their own lane
   above the plot, with short labels in up to two rows and a faint line down through the plot. */
(function () {
  const S = window.SPOT;
  const el = document.getElementById("spot-chart");
  if (!S || !el || !window.Plotly) return;

  Plotly.register({
    moduleType: "locale", name: "nb", dictionary: {},
    format: {
      days: ["søndag", "mandag", "tirsdag", "onsdag", "torsdag", "fredag", "lørdag"],
      shortDays: ["søn", "man", "tir", "ons", "tor", "fre", "lør"],
      months: ["januar", "februar", "mars", "april", "mai", "juni", "juli", "august", "september",
        "oktober", "november", "desember"],
      shortMonths: ["jan", "feb", "mar", "apr", "mai", "jun", "jul", "aug", "sep", "okt", "nov", "des"],
      date: "%d.%m.%Y", decimal: ",", thousands: "\u00a0",
    },
  });

  const ZONES = ["NO1", "NO2", "NO3", "NO4", "NO5", "NORGE"];
  const PERIODS = [
    { id: "24t", label: "24 t", src: "hourly", days: 1 },
    { id: "uke", label: "Uke", src: "hourly", days: 7 },
    { id: "maned", label: "Måned", src: "hourly", days: 30 },
    { id: "aar", label: "År", src: "daily", days: 365 },
    { id: "5aar", label: "5 år", src: "daily", days: 5 * 365 + 1 },
    { id: "alle", label: "Alle år", src: "weekly", days: null },
  ];
  const UNITS = { ore: "øre/kWh", eur: "EUR/MWh" };
  const SYMBOL = { kabel: "◆", politikk: "●", marked: "■", annet: "▲" };
  const state = { zones: new Set(["NO1", "NO2", "NO3", "NO4", "NO5"]), period: "uke", unit: "ore" };

  // --- time helpers: all times are Norwegian local time as "YYYY-MM-DD HH:MM" strings --------
  const osloNow = new Intl.DateTimeFormat("sv-SE", {
    timeZone: "Europe/Oslo", year: "numeric", month: "2-digit", day: "2-digit",
    hour: "2-digit", minute: "2-digit", hour12: false,
  }).format(new Date()).replace(",", "");
  const toMs = (s) => Date.parse(s.replace(" ", "T") + (s.length > 10 ? ":00Z" : "T00:00:00Z"));
  const toStr = (ms) => new Date(ms).toISOString().slice(0, 16).replace("T", " ");
  const DAY = 86400000;
  const anchor = osloNow < S.lastHour ? osloNow : S.lastHour; // "now", or the last hour we have
  const today = anchor.slice(0, 10);

  const fmt = (v, d = 1) => (v == null ? "–" : v.toFixed(d).replace(".", ",").replace("-", "−"));
  const dateNb = (s) => {
    const [y, m, d] = s.slice(0, 10).split("-").map(Number);
    return `${d}. ${["jan.", "feb.", "mars", "apr.", "mai", "juni", "juli", "aug.", "sep.", "okt.", "nov.", "des."][m - 1]} ${y}`;
  };
  const isDark = () => document.body.classList.contains("quarto-dark");
  const colour = (z) => (z === "NORGE" && isDark() ? "#c9c5d4" : S.zones[z].farge);

  // --- controls ------------------------------------------------------------------------------
  function todayMean(zone) {
    const h = S.hourly, s = h.series[zone];
    if (!s) return null;
    const vals = [];
    for (let i = s.i0; i < h.t.length; i++) {
      if (h.t[i].startsWith(today) && s.ore[i - s.i0] != null) vals.push(s.ore[i - s.i0]);
    }
    return vals.length ? vals.reduce((a, b) => a + b, 0) / vals.length : null;
  }

  const zoneBox = document.getElementById("spot-zones");
  for (const z of ZONES) {
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.zone = z;
    const dotted = z === "NORGE" ? ' class="dotted"' : "";
    b.innerHTML = `<i${dotted} style="background:${S.zones[z].farge};border-color:${S.zones[z].farge}"></i>` +
      `<span>${S.zones[z].navn}</span><b>${fmt(todayMean(z), 0)}</b>`;
    b.title = z === "NORGE" ? "Snitt av de fem områdene, vektet med forbruket" : "";
    b.addEventListener("click", () => {
      if (state.zones.has(z)) { if (state.zones.size > 1) state.zones.delete(z); }
      else state.zones.add(z);
      render();
    });
    zoneBox.appendChild(b);
  }
  document.getElementById("spot-today").textContent =
    `Snitt for ${anchor.slice(0, 10) === osloNow.slice(0, 10) ? "i dag" : dateNb(today)}, øre/kWh uten mva. Klikk for å vise eller skjule.`;

  function segment(boxId, options, key) {
    const box = document.getElementById(boxId);
    for (const [id, label] of options) {
      const b = document.createElement("button");
      b.type = "button"; b.textContent = label; b.dataset.id = id;
      b.addEventListener("click", () => { state[key] = id; render(); });
      box.appendChild(b);
    }
    return box;
  }
  const periodBox = segment("spot-period", PERIODS.map((p) => [p.id, p.label]), "period");
  const unitBox = segment("spot-unit", Object.entries(UNITS), "unit");

  // --- data for the current choice -----------------------------------------------------------
  function windowFor(p) {
    const src = S[p.src];
    const last = src.t[src.t.length - 1];
    let start;
    if (p.days == null) start = src.t[0];
    else if (p.src === "hourly") start = toStr(toMs(anchor) - p.days * DAY);
    else start = toStr(toMs(last) - p.days * DAY).slice(0, 10);
    return { src, start, last };
  }

  function traces(p, win) {
    const out = [], ends = [];
    const unit = state.unit, back = p.src === "daily" ? 365 : p.src === "weekly" ? 52 : null;
    let lo = Infinity, hi = -Infinity;
    const band = state.zones.size === 1 && p.src !== "hourly";
    for (const z of ZONES) {
      if (!state.zones.has(z)) continue;
      const s = win.src.series[z];
      if (!s) continue;
      const x = [], y = [], text = [], ylo = [], yhi = [];
      for (let k = 0; k < s[unit].length; k++) {
        const t = win.src.t[s.i0 + k];
        if (t < win.start) continue;
        const v = s[unit][k];
        x.push(t); y.push(v);
        const prev = back != null && k - back >= 0 ? s[unit][k - back] : null;
        text.push(`${fmt(v)}${prev != null ? ` <span style="opacity:.7">(i fjor ${fmt(prev)})</span>` : ""}`);
        if (band) { ylo.push(s[unit + "_lo"][k]); yhi.push(s[unit + "_hi"][k]); }
        if (v != null) { lo = Math.min(lo, v); hi = Math.max(hi, v); }
      }
      if (!x.length) continue;
      if (band) {
        for (const v of [...ylo, ...yhi]) if (v != null) { lo = Math.min(lo, v); hi = Math.max(hi, v); }
        out.push({ x, y: yhi, mode: "lines", line: { width: 0 }, hoverinfo: "skip", showlegend: false });
        out.push({ x, y: ylo, mode: "lines", line: { width: 0 }, fill: "tonexty", hoverinfo: "skip",
          fillcolor: "rgba(128,128,128,0.18)", showlegend: false });
      }
      out.push({
        x, y, text, mode: "lines", name: S.zones[z].navn,
        line: { color: colour(z), width: z === "NORGE" ? 2.5 : 2, dash: z === "NORGE" ? "dot" : "solid",
          shape: p.src === "hourly" ? "hv" : "linear" },
        hovertemplate: `${S.zones[z].navn}: %{text}<extra></extra>`,
      });
      let j = y.length - 1;
      while (j > 0 && y[j] == null) j--;
      ends.push({ z, x: x[j], v: y[j] });
    }
    if (band) ends.bandNote = `Det grå båndet viser laveste og høyeste time hver${p.src === "daily" ? "t døgn" : " uke"}.`;
    return { out, ends, lo, hi };
  }

  // Short labels in up to two rows; returns annotations and shapes.
  function eventLane(x0, x1, plotW, top) {
    const t0 = toMs(x0), t1 = toMs(x1);
    const narrow = el.clientWidth < 600;
    const norwegian = [...state.zones].filter((z) => z !== "NORGE");
    const shown = S.events.filter((e) => {
      const t = toMs(e.dato);
      if (t < t0 || t > t1) return false;
      const local = e.områder.filter((a) => /^NO[1-5]$/.test(a));
      if (!local.length || state.zones.has("NORGE")) return true; // "NO" and foreign areas: always
      return local.some((a) => norwegian.includes(a));
    });
    // Every event gets its category symbol on a base line just above the plot; the short label
    // goes in one of two rows above it when there is room, so labels and symbols never collide.
    const rows = [-Infinity, -Infinity];
    const baseY = top + 0.018, rowY = [top + 0.065, top + 0.12];
    const ink = isDark() ? "#b5b1c0" : "#5c6068";
    const ann = [], shapes = [];
    for (const e of shown) {
      const px = ((toMs(e.dato) - t0) / (t1 - t0)) * plotW;
      const desc = e.beskrivelse.replace(/(.{1,70})(\s|$)/g, "$1<br>");
      const hovertext = `<b>${e.tittel}</b><br>${dateNb(e.dato)} · ${e.kilde}<br>${desc}<i>Klikk for kilden</i>`;
      let yTop = baseY;
      if (!narrow) {
        const w = 6.3 * e.kort.length + 4;
        const right = px + w > plotW;
        const left = right ? px - w : px;
        const r = rows.findIndex((end) => left > end + 10);
        if (r >= 0) {
          rows[r] = left + w;
          yTop = rowY[r];
          ann.push({ x: e.dato, y: rowY[r], xref: "x", yref: "paper", text: e.kort, showarrow: false,
            xanchor: right ? "right" : "left", yanchor: "middle", xshift: right ? -3 : 3,
            font: { size: 11.5, color: ink }, hovertext, hoverlabel: { align: "left" }, captureevents: true, url: e.url });
        }
      }
      ann.push({ x: e.dato, y: baseY, xref: "x", yref: "paper", text: SYMBOL[e.kategori], showarrow: false,
        xanchor: "center", yanchor: "middle", font: { size: 11, color: ink }, hovertext,
        hoverlabel: { align: "left" }, captureevents: true, url: e.url });
      shapes.push({ type: "line", xref: "x", yref: "paper", x0: e.dato, x1: e.dato, y0: 0, y1: yTop + 0.02,
        line: { color: "rgba(128,128,128,0.45)", width: 1, dash: "dot" }, layer: "below" });
    }
    return { ann, shapes, any: shown.length > 0 };
  }

  // Name and last value at the end of each line, pushed apart so they do not overlap.
  function endLabels(ends, y0, y1, plotH) {
    const px = (v) => ((v - y0) / (y1 - y0)) * plotH;
    const items = ends.filter((e) => e.v != null).map((e) => ({ ...e, p: px(e.v) })).sort((a, b) => a.p - b.p);
    for (let i = 1; i < items.length; i++) items[i].p = Math.max(items[i].p, items[i - 1].p + 15);
    const over = items.length ? items[items.length - 1].p - plotH : 0;
    if (over > 0) for (const it of items) it.p -= over;
    return items.map((it) => ({
      x: it.x, y: y0 + (it.p / plotH) * (y1 - y0), xref: "x", yref: "y", showarrow: false,
      xanchor: "left", xshift: 6, text: `<b>${S.zones[it.z].navn.replace(/^NO\d /, "")}</b> ${fmt(it.v, 0)}`,
      font: { size: 12, color: colour(it.z) },
    }));
  }

  function render() {
    const p = PERIODS.find((q) => q.id === state.period);
    for (const b of zoneBox.children) b.setAttribute("aria-pressed", state.zones.has(b.dataset.zone));
    for (const b of periodBox.children) b.setAttribute("aria-pressed", b.dataset.id === state.period);
    for (const b of unitBox.children) b.setAttribute("aria-pressed", b.dataset.id === state.unit);

    const win = windowFor(p);
    const { out, ends, lo, hi } = traces(p, win);
    const margin = { l: 55, r: 115, t: 10, b: 40 };
    const W = el.clientWidth, H = el.clientHeight;
    const plotW = W - margin.l - margin.r, plotH = H - margin.t - margin.b;

    const x0 = p.src === "hourly" ? win.start : win.start;
    const xEnd = p.src === "hourly" ? toStr(toMs(win.last) + 3600000) : win.last;
    const lane = eventLane(x0, xEnd, plotW, 0.82);
    const top = lane.any ? 0.82 : 0.97;
    const pad = (hi - lo) * 0.06 || 1;
    const y0 = Math.min(0, lo - pad), y1 = hi + pad;

    const dark = isDark();
    const ink = dark ? "#e9e7ee" : "#343a40", grid = "rgba(128,128,128,0.25)";
    const shapes = [...lane.shapes];
    const ann = [...lane.ann, ...endLabels(ends, y0, y1, plotH * top)];

    // Only NO2 has open prices before December 2021.
    const others = [...state.zones].some((z) => z !== "NO2");
    if (others && win.start < S.openFrom) {
      shapes.push({ type: "rect", xref: "x", yref: "paper", x0, x1: S.openFrom, y0: 0, y1: top,
        fillcolor: "rgba(128,128,128,0.09)", line: { width: 0 }, layer: "below" });
      ann.push({ x: x0, y: 0.01, xref: "x", yref: "paper", xanchor: "left", yanchor: "bottom", showarrow: false,
        text: "Bare NO2 har åpne priser før des. 2021", font: { size: 11.5, color: dark ? "#b5b1c0" : "#5c6068" } });
    }
    // "Now" line on the hourly views; tomorrow's prices to the right of it.
    if (p.src === "hourly") {
      shapes.push({ type: "line", xref: "x", yref: "paper", x0: anchor, x1: anchor, y0: 0, y1: top,
        line: { color: ink, width: 1 } });
      ann.push({ x: anchor, y: top, xref: "x", yref: "paper", yanchor: "bottom", showarrow: false,
        text: anchor === osloNow ? "nå" : "siste pris", font: { size: 11, color: ink } });
    }

    const tick = { "24t": "%H:%M<br>%a %-d.", uke: "%a %-d. %b", maned: "%-d. %b", aar: "%b %Y", "5aar": "%Y", alle: "%Y" }[p.id];
    const hover = { hourly: "%A %-d. %b %Y kl. %H:%M", daily: "%A %-d. %b %Y", weekly: "Uke fra %-d. %b %Y" }[p.src];
    const layout = {
      margin, height: H, paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)",
      font: { family: "system-ui, -apple-system, Segoe UI, sans-serif", size: 13, color: ink },
      separators: ", ", showlegend: false, hovermode: "x unified",
      hoverlabel: { bgcolor: dark ? "#222029" : "#ffffff", bordercolor: "rgba(128,128,128,0.5)" },
      xaxis: { range: [x0, xEnd], tickformat: tick, hoverformat: hover, showgrid: false, linecolor: grid,
        ticks: "outside", tickcolor: grid, fixedrange: false },
      yaxis: { domain: [0, top], range: [y0, y1], gridcolor: grid, zeroline: true, zerolinecolor: "rgba(128,128,128,0.6)",
        title: { text: UNITS[state.unit], standoff: 8 }, ticksuffix: "" },
      shapes, annotations: ann,
    };
    Plotly.react(el, out, layout, { displaylogo: false, modeBarButtons: [["toImage", "resetScale2d"]], locale: "nb", responsive: false });

    const notes = [];
    if (p.src === "hourly") notes.push("Timepriser. Fra oktober 2025 settes prisen per kvarter, og her vises snittet per time.");
    if (p.src === "daily") notes.push("Døgnsnitt.");
    if (p.src === "weekly") notes.push("Ukesnitt.");
    if (ends.bandNote) notes.push(ends.bandNote);
    if (state.zones.has("NORGE")) notes.push("Norge er et snitt av de fem områdene, vektet med forbruket hver måned (Elhub).");
    if (others && win.start < S.openFrom) notes.push("NO1, NO3, NO4 og NO5 har åpne priser fra desember 2021.");
    if (state.unit === "ore" && win.start < S.openFrom) notes.push("NO2 før desember 2021 er regnet om fra euro med kursen fra Norges Bank.");
    document.getElementById("spot-note").textContent = notes.join(" ");
  }

  let wired = false;
  function wire() {
    if (wired || !el.on) return;
    wired = true;
    el.on("plotly_clickannotation", (ev) => { if (ev.annotation && ev.annotation.url) window.open(ev.annotation.url, "_blank", "noopener"); });
  }

  render(); wire();
  let timer;
  window.addEventListener("resize", () => { clearTimeout(timer); timer = setTimeout(render, 150); });
  new MutationObserver(render).observe(document.body, { attributes: true, attributeFilter: ["class"] });
})();
