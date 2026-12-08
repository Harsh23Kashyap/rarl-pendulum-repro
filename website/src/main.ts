import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type Mode = "rarl" | "random" | "baseline";
interface Policy { mode: Mode; seed: number; heavy_score: number; curve: Record<string, number>; force_profile: { ratio: number | null; n_high: number; n_low: number } | null }

const PREFS_KEY = "rarl-pendulum-bench";
const MODES: Mode[] = ["rarl", "random", "baseline"];
const NAMES: Record<Mode, string> = { rarl: "RARL", random: "Random force", baseline: "Baseline, no force" };
const HEAVY = ["12", "16", "20", "24", "32"];
const EXPORT_CLAIMS = ["C1", "C11", "C16", "C17", "C18"];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const svgNS = "http://www.w3.org/2000/svg";

let data: StudyData;
let policies: Policy[] = [];
let masses: string[] = [];
let seed = 103;
let highlight = -1;
let playback: Playback | undefined;

const fmt = (v: number) => v.toFixed(1);
const signed = (v: number) => (v > 0 ? "+" : "") + v.toFixed(1);

function el<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Record<string, string | number>, parent: Element): SVGElementTagNameMap[K] {
  const node = document.createElementNS(svgNS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  parent.appendChild(node);
  return node;
}

function policy(mode: Mode, s = seed): Policy {
  return policies.find((p) => p.mode === mode && p.seed === s)!;
}

function fillClaims(): void {
  const byId = new Map(data.claims.map((c) => [c.id, c]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((node) => {
    node.textContent = byId.get(node.dataset.claim!)?.text ?? "";
  });
  const list = document.querySelector("#claim-list")!;
  list.replaceChildren(...data.claims.map((c) => {
    const li = document.createElement("li");
    li.textContent = `${c.text} (${(c as { label?: string }).label ?? ""})`;
    return li;
  }));
}

function drawChart(): void {
  const svg = document.querySelector<SVGSVGElement>("#chart")!;
  [...svg.children].forEach((c) => { if (c.tagName !== "title") c.remove(); });
  const L = 56, R = 620, T = 16, B = 280;
  const xs = masses.map((_, i) => L + 20 + (i * (R - L - 40)) / (masses.length - 1));
  const y = (v: number) => B - (v / 1000) * (B - T);
  const first = masses.indexOf(HEAVY[0]);
  el("rect", { x: xs[first] - 24, y: T, width: R - xs[first] + 4, height: B - T, class: "heavy" }, svg);
  el("text", { x: xs[first] - 16, y: T + 18, class: "heavy-label" }, svg).textContent = "heavy masses";
  for (const v of [0, 250, 500, 750, 1000]) {
    el("line", { x1: L, x2: R, y1: y(v), y2: y(v), class: "grid" }, svg);
    el("text", { x: L - 8, y: y(v) + 4, class: "tick", "text-anchor": "end" }, svg).textContent = String(v);
  }
  if (highlight >= 0) el("rect", { x: xs[highlight] - 18, y: T, width: 36, height: B - T, class: "cursor" }, svg);
  masses.forEach((m, i) => {
    const r = 3 + Math.sqrt(Number(m)) * 1.6;
    el("line", { x1: xs[i], x2: xs[i], y1: B + 6, y2: B + 26, class: "rod" }, svg);
    el("circle", { cx: xs[i], cy: B + 26 + r, r, class: i === highlight ? "bob on" : "bob" }, svg);
    el("text", { x: xs[i], y: B + 72, class: "tick", "text-anchor": "middle" }, svg).textContent = `x${m}`;
  });
  el("text", { x: (L + R) / 2, y: 374, class: "axis", "text-anchor": "middle" }, svg).textContent = "pole mass, multiple of the default";
  el("text", { x: 14, y: (T + B) / 2, class: "axis", "text-anchor": "middle", transform: `rotate(-90 14 ${(T + B) / 2})` }, svg).textContent = "return";
  const shown = highlight >= 0 ? highlight : masses.length - 1;
  for (const mode of [...MODES].reverse()) {
    const p = policy(mode);
    const pts = masses.slice(0, shown + 1).map((m, i) => `${xs[i]},${y(p.curve[m])}`).join(" ");
    el("polyline", { points: pts, class: `l-${mode}`, fill: "none" }, svg);
    masses.slice(0, shown + 1).forEach((m, i) => {
      const cx = xs[i], cy = y(p.curve[m]);
      if (mode === "rarl") el("circle", { cx, cy, r: 4.5, class: `m-${mode}` }, svg);
      else if (mode === "random") el("rect", { x: cx - 4, y: cy - 4, width: 8, height: 8, class: `m-${mode}` }, svg);
      else el("path", { d: `M${cx} ${cy - 5} L${cx + 5} ${cy + 4} L${cx - 5} ${cy + 4} Z`, class: `m-${mode}` }, svg);
    });
  }
}

function renderSeed(): void {
  document.querySelectorAll<HTMLButtonElement>("#seeds button").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === seed)));
  document.querySelector("#seed-h")!.textContent = `Training seed ${seed}`;
  const scores = document.querySelector("#scores")!;
  scores.replaceChildren();
  for (const mode of MODES) {
    const dt = document.createElement("dt"); dt.textContent = `${NAMES[mode]}, heavy score`;
    const dd = document.createElement("dd"); dd.textContent = `${fmt(policy(mode).heavy_score)} of 1000`;
    scores.append(dt, dd);
  }
  const diff = (data.pair_diffs as Record<string, number>)[String(seed)];
  document.querySelector("#pair-diff")!.textContent = `RARL minus random force on this seed: ${signed(diff)}`;
  const fp = policy("rarl").force_profile;
  document.querySelector("#force-note")!.textContent = fp && fp.ratio !== null
    ? `RARL force ratio near failure: ${fp.ratio.toFixed(2)}, on ${fp.n_high} high-angle steps.`
    : "RARL force ratio near failure: undefined, because the pole angle never passed 0.1 rad.";
  const table = document.querySelector<HTMLTableElement>("#curve-table")!;
  const caption = table.caption!;
  table.replaceChildren(caption);
  const head = table.createTHead().insertRow();
  ["Arm", ...masses.map((m) => `x${m}`), "Heavy score"].forEach((t) => { const th = document.createElement("th"); th.scope = "col"; th.textContent = t; head.appendChild(th); });
  const body = table.createTBody();
  for (const mode of MODES) {
    const row = body.insertRow();
    const th = document.createElement("th"); th.scope = "row"; th.textContent = NAMES[mode]; row.appendChild(th);
    masses.forEach((m) => { const td = row.insertCell(); td.textContent = fmt(policy(mode).curve[m]); if (HEAVY.includes(m)) td.className = "h"; });
    row.insertCell().textContent = fmt(policy(mode).heavy_score);
  }
  drawChart();
}

function setPlayState(s: "playing" | "paused" | "done"): void {
  document.querySelector("#playstate")!.textContent = s;
  document.querySelector("#play")!.textContent = s === "playing" ? "Pause" : "Add weight";
}

function render(): void {
  fillClaims();
  policies = data.policies as Policy[];
  masses = Object.keys(policies[0].curve).sort((a, b) => Number(a) - Number(b));
  const seeds = [...new Set(policies.map((p) => p.seed))].sort((a, b) => a - b);
  const saved = readPrefs(PREFS_KEY, { seed: 103 });
  seed = seeds.includes(Number(saved.seed)) ? Number(saved.seed) : 103;
  const row = document.querySelector("#seeds")!;
  row.replaceChildren(...seeds.map((s) => {
    const b = document.createElement("button");
    b.type = "button"; b.dataset.seed = String(s); b.textContent = `Seed ${s}`;
    b.addEventListener("click", () => { seed = s; writePrefs(PREFS_KEY, { seed }); renderSeed(); });
    return b;
  }));
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  play.hidden = reducedMotion.matches;
  playback = new Playback(masses.length, 600, (i) => { highlight = i; drawChart(); }, setPlayState);
  play.onclick = () => { if (play.textContent === "Pause") playback!.pause(); else { if (highlight < 0 || highlight >= masses.length - 1) playback!.jump(0); playback!.play(); } };
  document.querySelector<HTMLButtonElement>("#reset")!.onclick = () => { playback!.pause(); highlight = -1; drawChart(); };
  document.querySelector<HTMLButtonElement>("#export")!.onclick = () => {
    const arms = Object.fromEntries(MODES.map((m) => [m, { heavy_score: policy(m).heavy_score, curve: policy(m).curve, force_profile: policy(m).force_profile }]));
    downloadJson(`rarl-pendulum-seed-${seed}.json`, { kind: "rarl-pendulum-seed", seed, heavy_masses: HEAVY, arms, rarl_minus_random: (data.pair_diffs as Record<string, number>)[String(seed)] }, data, EXPORT_CLAIMS);
    document.querySelector("#export-status")!.textContent = `Saved rarl-pendulum-seed-${seed}.json. Check it with tools/check_export.py.`;
  };
  renderSeed();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    data = await loadData();
    if (!Array.isArray(data.policies) || typeof data.pair_diffs !== "object") throw new Error("unexpected data shape");
    render();
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
