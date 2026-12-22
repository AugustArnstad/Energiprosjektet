/* The scenario page: looks up a precomputed scenario and draws it. No model runs in the browser.
   Each row of a scenario file: [price per month, price per year (x10), German change, trade (x10 TWh),
   water at the end (x10 TWh), flag]. The first four numbers come as [middle, lowest, highest]. */
(function () {
  const AREAS = { NO1: "Øst", NO2: "Sørvest", NO3: "Midt", NO4: "Nord", NO5: "Vest" };
  const ORDER = ["NO2", "NO1", "NO5", "NO3", "NO4"];
  const PARTNERS = ["Tyskland", "Storbritannia", "Nederland", "Danmark", "Sverige og<br>Finland"];
  const AS_WAS = { nordlink: 1400, nsl: 1449, water: 0, wind: 0, load: 0 };
  const signed = (v) => (v > 0 ? "+" : "−") + Math.abs(v);
  const steps = (list, unit) => list.map((v) => [v, v ? signed(Math.round(v * 100)) + unit : "Som før"]);
  const SWITCHES = {
    period: ["År", [["2025", "2025"], ["siste52", "Siste 52 uker"]]],
    nordlink: ["Kabelen til Tyskland, høyst MW", [[0, "Stengt"], [700, "700"], [1400, "Som før"]]],
    nsl: ["Kabelen til Storbritannia, høyst MW", [[0, "Stengt"], [700, "700"], [1100, "1100"], [1449, "Som før"]]],
    water: ["Vann i norske magasiner ved start, prosentpoeng", steps([-0.1, -0.05, 0, 0.05, 0.1], "")],
    load: ["Strømforbruk i Norge, prosent", steps([-0.1, -0.05, 0, 0.05, 0.1], "")],
    wind: ["Vindkraft i Tyskland", steps([-0.2, 0, 0.2], " %")],
  };
  const TRY = {
    "Steng kabelen til Tyskland": { nordlink: 0 },
    "Steng begge de nye kablene": { nordlink: 0, nsl: 0 },
    "Mindre vann": { water: -0.1 },
    "Mer forbruk": { load: 0.05 },
    "Lite vind i Tyskland": { wind: -0.2 },
    "Slik det var": {},
  };
  // The page opens on the first example; an address with # opens on what it says
  const state = { period: "2025", area: "NO2", ...AS_WAS, nordlink: 0 };
  const files = {};
  const el = (id) => document.getElementById("sc-" + id);
  const nb = (v, d = 0) => (Math.abs(v) < 0.5 * 10 ** -d ? 0 : v)
    .toLocaleString("nb-NO", { minimumFractionDigits: d, maximumFractionDigits: d });
  const span = (lo, hi, d = 0) => (nb(lo, d) === nb(hi, d) ? nb(lo, d) : `${nb(lo, d)}–${nb(hi, d)}`);

  /* "5–14 øre lavere", or null when both ends round to zero */
  function change(lo, hi, unit, up, down, d = 0) {
    if (nb(lo, d) === "0" && nb(hi, d) === "0") return null;
    if (d && nb(lo, d) === nb(0, d) && nb(hi, d) === nb(0, d)) return null;
    if (lo >= 0) return `${span(lo, hi, d)}${unit} ${up}`;
    if (hi <= 0) return `${span(-hi, -lo, d)}${unit} ${down}`;
    return `fra ${nb(-lo, d)}${unit} ${down} til ${nb(hi, d)}${unit} ${up}`;
  }
  const isWas = () => Object.keys(AS_WAS).every((k) => state[k] === AS_WAS[k]);
  const month = (m) => new Date(m + "-15").toLocaleDateString("nb-NO", { month: "short" }).replace(".", "").slice(0, 3);

  function build() {
    for (const [key, [title, options]] of Object.entries(SWITCHES)) {
      const f = document.createElement("fieldset");
      f.innerHTML = `<legend>${title}</legend><div class="options">` + options.map(([v, text]) =>
        `<label><input type="radio" name="sc-${key}" value="${v}" class="${v === AS_WAS[key] || key === "period" ? "was" : ""}"><span>${text}</span></label>`).join("") + "</div>";
      f.addEventListener("change", (e) => {
        state[key] = key === "period" ? e.target.value : Number(e.target.value);
        update();
      });
      el(key === "period" ? "period" : "switches").append(f);
    }
    // The shortcuts: one radio list. "Egendefinert" shows up when the switches match none of them.
    for (const [text, values] of [...Object.entries(TRY), ["Egendefinert", null]]) {
      const l = document.createElement("label");
      l.innerHTML = `<input type="radio" name="sc-try"><span>${text}</span>`;
      const input = l.querySelector("input");
      if (values) {
        input.values = { ...AS_WAS, ...values };
        input.onchange = () => { Object.assign(state, input.values); update(); };
      } else {
        l.className = "custom";
        input.disabled = true;
      }
      el("try").append(l);
    }
    for (const z of ORDER) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "area";
      b.id = "sc-" + z;
      b.innerHTML = `<span class="name"><b>${AREAS[z]}</b> <small>${z}</small></span>
        <span class="value"></span><span class="delta"></span>`;
      b.onclick = () => { state.area = z; update(); };
      el("areas").append(b);
    }
  }

  function headline(d, y, same) {
    if (same) return "Velg et eksempel, eller endre noe selv.";
    const rel = ORDER.map((z) => {
      const i = d.zones.indexOf(z);
      const p = d.price_year[i];
      const small = Math.max(Math.abs(y[1][i]), Math.abs(y[2][i])) * 10 < 2.5 * p;
      return { z, mid: (10 * y[0][i]) / p, text: small ? null : change((10 * y[1][i]) / p, (10 * y[2][i]) / p, " prosent", "dyrere", "billigere") };
    }).sort((a, b) => Math.abs(b.mid) - Math.abs(a.mid));
    const [most, least] = [rel[0], rel[4]];
    if (!most.text) return "Prisene er nesten uendret i hele landet.";
    const name = (r) => AREAS[r.z] + "-Norge";
    return `Strømmen i ${name(most)} blir ${most.text}. I ${name(least)} ${least.text ? "blir den " + least.text : "er prisen nesten uendret"}.`;
  }

  async function update() {
    const d = (files[state.period] ??= await (await fetch(`scenario/scenarios_${state.period}.json`)).json());
    for (const key of Object.keys(SWITCHES))
      document.querySelector(`input[name="sc-${key}"][value="${state[key]}"]`).checked = true;
    const same = isWas();
    let index = 0;
    for (const [key, values] of Object.entries(d.axes)) index = index * values.length + values.indexOf(state[key]);
    const [p, y, , x, w, flag] = d.rows[index];
    let known = false;
    for (const input of el("try").querySelectorAll("input")) {
      if (!input.values) continue;
      input.checked = Object.keys(AS_WAS).every((k) => input.values[k] === state[k]);
      known ||= input.checked;
    }
    const custom = el("try").querySelector(".custom");
    custom.hidden = known;
    custom.querySelector("input").checked = !known;
    if (!known) el("own").open = true;
    history.replaceState(null, "", "#" + new URLSearchParams(Object.entries(state).filter(([k, v]) => v !== AS_WAS[k])));

    el("headline").textContent = headline(d, y, same);
    const notes = [];
    if (flag & 1) notes.push("Med disse valgene ville magasinene rent over. Da kunne prisen falt mer enn vist.");
    if (flag & 2) notes.push("Med disse valgene kommer magasinene lavere enn noen gang siden 1995. Da kunne prisen steget mer enn vist.");
    else if (state.period === "siste52" && (state.water < 0 || state.load > 0))
      notes.push("Det var allerede lite vann i denne perioden. Prisen kunne steget mer enn vist.");
    el("warn").hidden = !notes.length;
    el("warn").textContent = notes.join(" ");

    // One card per area: the price as it was, the model's span and the change in percent
    for (const z of ORDER) {
      const i = d.zones.indexOf(z), was = d.price_year[i];
      const [lo, hi] = [Math.max(0, was + y[1][i] / 10), was + y[2][i] / 10];
      const card = el(z);
      const flat = nb(lo) === nb(was) && nb(hi) === nb(was);
      card.setAttribute("aria-pressed", z === state.area);
      card.querySelector(".value").innerHTML = same || flat ? `${nb(was)} øre`
        : `${nb(was)} → <strong>${span(lo, hi)} øre</strong>`;
      card.querySelector(".delta").textContent = same ? "slik det var"
        : flat ? "nesten uendret"
        : change((100 * (lo - was)) / was, (100 * (hi - was)) / was, " %", "dyrere", "billigere") || "nesten uendret";
    }
    el("areas-note").textContent = `Snittpris ${state.period === "2025" ? "i 2025" : "siste 52 uker"}, øre/kWh uten avgifter. Trykk på et kort for å se måned for måned.`;
    drawMonths(d, p, same);
    drawTrade(d, x, w, same);
  }

  function look() {
    const css = getComputedStyle(document.querySelector(".scenario"));
    const v = (n) => css.getPropertyValue(n).trim();
    const dark = document.body.classList.contains("quarto-dark");
    return { was: v("--was"), model: v("--model"), band: v("--band"), grid: "rgba(128,128,128,0.22)",
      ink: dark ? "#e9e7ee" : "#343a40", paper: dark ? "#222029" : "#ffffff" };
  }
  const base = (c) => ({ template: "none", separators: ", ", paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)",
    font: { family: "'Source Sans 3', system-ui, sans-serif", size: 14, color: c.ink },
    hoverlabel: { bgcolor: c.paper, bordercolor: "rgba(128,128,128,0.5)", font: { color: c.ink } } });
  const CONFIG = { displayModeBar: false, responsive: true };

  function drawMonths(d, p, same) {
    const c = look(), i = d.zones.indexOf(state.area), was = d.price[i];
    const [mid, lo, hi] = p.map((v) => v[i].map((change, m) => was[m] + change));
    const xs = d.months.map((m) => m + "-15");
    el("months-title").textContent = `Måned for måned i ${AREAS[state.area]}-Norge`;
    const model = same ? [] : [
      { x: [...xs, ...xs.slice().reverse()], y: [...hi, ...lo.slice().reverse()], fill: "toself", fillcolor: c.band,
        line: { width: 0 }, mode: "lines", hoverinfo: "skip", showlegend: false },
      { x: xs, y: mid, mode: "lines", line: { color: c.model, dash: "dash", width: 2.5 }, name: "I modellen",
        customdata: mid.map((_, m) => span(lo[m], hi[m])), hovertemplate: "I modellen: %{customdata} øre<extra></extra>" },
    ];
    Plotly.react(el("months"), [...model, { x: xs, y: was, mode: "lines", line: { color: c.was, width: 3 }, name: "Slik var det",
      hovertemplate: "Slik var det: %{y:.0f} øre<extra></extra>" }],
      { ...base(c), margin: { l: 42, r: 10, t: 30, b: 38 }, hovermode: "x unified", showlegend: true,
        legend: { orientation: "h", x: 0, y: 1.14, traceorder: "reversed" },
        yaxis: { range: [Math.min(0, ...lo), 1.1 * Math.max(...was, ...hi)], gridcolor: c.grid, zerolinecolor: c.grid },
        xaxis: { tickvals: xs, ticktext: d.months.map((m, k) => month(m) + (k === 0 || m.endsWith("-01") ? "<br>" + m.slice(0, 4) : "")),
          hoverformat: "%m.%Y", showgrid: false, range: [d.months[0] + "-04", d.months.at(-1) + "-22"] } }, CONFIG);
  }

  function drawTrade(d, x, w, same) {
    const c = look(), [mid, lo, hi] = x.map((r) => r.map((v) => v / 10));
    const south = change(w[1][0] / 10, w[2][0] / 10, " TWh", "mer", "mindre", 1);
    const north = change(w[1][1] / 10, w[2][1] / 10, " TWh", "mer", "mindre", 1);
    el("trade-note").textContent = same ? "Netto ut av Norge, TWh"
      : "Netto ut av Norge, TWh. Grå: slik var det. Lilla: i modellen. Vann i magasinene til slutt: " + (south || north
        ? [south && south + " i sør", north && north + " i midt og nord"].filter(Boolean).join(", ") + "." : "nesten uendret.");
    const bars = [{ type: "bar", orientation: "h", y: PARTNERS, x: d.net, name: "Slik var det", marker: { color: c.was },
      hovertemplate: "Slik var det: %{x:.1f} TWh<extra>%{y}</extra>" }];
    if (!same) bars.unshift({ type: "bar", orientation: "h", y: PARTNERS, x: mid, name: "I modellen",
      marker: { color: c.band, line: { color: c.model, width: 2 } }, customdata: lo.map((v, i) => span(v, hi[i], 1)),
      error_x: { type: "data", symmetric: false, color: c.model, thickness: 1.5, width: 4,
        array: hi.map((v, i) => v - mid[i]), arrayminus: lo.map((v, i) => mid[i] - v) },
      hovertemplate: "I modellen: %{customdata} TWh<extra>%{y}</extra>" });
    const all = [...d.net, ...lo, ...hi];
    Plotly.react(el("trade"), bars, { ...base(c), barmode: "group", bargap: 0.3, showlegend: false,
      margin: { l: 95, r: 12, t: 10, b: 38 },
      xaxis: { range: [1.12 * Math.min(-1, ...all), 1.1 * Math.max(8, ...all)], gridcolor: c.grid, zerolinecolor: c.ink },
      yaxis: { autorange: "reversed" } }, CONFIG);
  }

  document.addEventListener("DOMContentLoaded", () => {
    if (location.hash.length > 1) Object.assign(state, AS_WAS);
    for (const [k, v] of new URLSearchParams(location.hash.slice(1)))
      if (k in state) state[k] = k === "period" || k === "area" ? v : Number(v);
    build();
    update();
    let dark = document.body.classList.contains("quarto-dark");
    new MutationObserver(() => {
      const now = document.body.classList.contains("quarto-dark");
      if (now !== dark) { dark = now; update(); }
    }).observe(document.body, { attributes: true, attributeFilter: ["class"] });
  });
})();
