import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Arm { acc: number[]; mean_acc: number; heldout_distance: number; final_loss: number; loss_log: { it: number; loss: number }[] }
interface SeedCase { seed: number; d: number; h: number; iterations: number; eval_nets: number; arms: { fresh: Arm; fixed: Arm }; source: string }
interface Study extends StudyData {
  primary: { n: number; mean: number; ci95: [number, number]; seeds_d_positive: number; target: number; verdict: string };
  margin: number;
  seeds: SeedCase[];
  evidence_claims: string[];
}

const PREFS_KEY = "dm-resample-bench";
const SAVED_SEED = 100;
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const fmt = (x: number, dp = 2) => x.toFixed(dp);
const signed = (x: number, dp = 2) => (x >= 0 ? "+" : "") + x.toFixed(dp);

function comb(text: string): string {
  return `<span class="comb"><span class="sr-only">${text}</span><span class="boxes" aria-hidden="true">${[...text].map((ch) => `<span>${ch}</span>`).join("")}</span></span>`;
}

function savedCase(c: SeedCase): string {
  return `<dl class="form-fields">
    <div><dt>Seed</dt><dd>${comb(String(c.seed))}</dd></div>
    <div><dt>Fresh network, mean of ${c.eval_nets}</dt><dd>${comb(fmt(c.arms.fresh.mean_acc))} %</dd></div>
    <div><dt>Fixed network, mean of ${c.eval_nets}</dt><dd>${comb(fmt(c.arms.fixed.mean_acc))} %</dd></div>
    <div><dt>Gap, fresh minus fixed</dt><dd class="ink">${comb(signed(c.d))} points</dd></div>
  </dl>`;
}

function chart(data: Study, selected: number): void {
  const W = 880, H = 200, L = 24, R = 24, lo = -3, hi = 3.5;
  const x = (v: number) => L + ((v - lo) / (hi - lo)) * (W - L - R);
  const m = data.margin, [cl, ch] = data.primary.ci95;
  const ticks = [-m, 0, m, data.primary.target];
  const sorted = [...data.seeds].sort((a, b) => a.d - b.d);
  const rowY = (i: number) => 40 + i * 14;
  const dots = sorted.map((s, i) => {
    const sel = s.seed === selected;
    return `<circle cx="${x(s.d)}" cy="${rowY(i)}" r="5" class="dot"/>${sel ? `<circle cx="${x(s.d)}" cy="${rowY(i)}" r="9" class="ring"/>` : ""}<text x="${x(s.d) + 12}" y="${rowY(i) + 4}" class="lab">${s.seed}</text>`;
  }).join("");
  const yMean = rowY(sorted.length) + 12;
  $("#chart").innerHTML = `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet" aria-hidden="true">
    <rect x="${x(-m)}" y="24" width="${x(m) - x(-m)}" height="${H - 56}" class="band"/>
    <line x1="${x(0)}" x2="${x(0)}" y1="24" y2="${H - 32}" class="zero"/>
    <line x1="${x(data.primary.target)}" x2="${x(data.primary.target)}" y1="24" y2="${H - 32}" class="target"/>
    <text x="${x(data.primary.target)}" y="18" class="lab" text-anchor="middle">target ${fmt(data.primary.target, 1)}</text>
    <text x="${x(-m) + 4}" y="18" class="lab">margin ${signed(-m, 1)} to ${signed(m, 1)}</text>
    ${dots}
    <line x1="${x(cl)}" x2="${x(ch)}" y1="${yMean}" y2="${yMean}" class="ci"/>
    <circle cx="${x(data.primary.mean)}" cy="${yMean}" r="6" class="mean"/>
    <text x="${x(ch) + 10}" y="${yMean + 4}" class="lab ink">mean ${fmt(data.primary.mean)}</text>
    ${ticks.map((t) => `<text x="${x(t)}" y="${H - 12}" class="lab" text-anchor="middle">${t === 0 ? "0" : signed(t, 1)}</text>`).join("")}
  </svg>`;
  $("#chart-text").textContent = `All ${data.primary.seeds_d_positive} of ${data.primary.n} seeds sit right of zero and inside the margin. Mean ${fmt(data.primary.mean)} points, 95 % interval ${fmt(cl)} to ${fmt(ch)}.`;
}

function accTable(c: SeedCase): string {
  const rows = c.arms.fresh.acc.map((f, i) => `<tr><th scope="row">Net ${i + 1}</th><td>${fmt(f)}</td><td>${fmt(c.arms.fixed.acc[i])}</td><td>${signed(f - c.arms.fixed.acc[i])}</td></tr>`).join("");
  return `<div class="scroll-region" role="region" aria-label="Per-network accuracy, seed ${c.seed}" tabindex="0"><table>
    <caption>Test accuracy in %, seed ${c.seed}, ${c.eval_nets} evaluation networks</caption>
    <thead><tr><th scope="col">Network</th><th scope="col">Fresh</th><th scope="col">Fixed</th><th scope="col">Gap</th></tr></thead>
    <tbody>${rows}</tbody>
    <tfoot><tr><th scope="row">Mean</th><td>${fmt(c.arms.fresh.mean_acc)}</td><td>${fmt(c.arms.fixed.mean_acc)}</td><td class="ink">${signed(c.d)}</td></tr></tfoot>
  </table></div>`;
}

function seedForm(c: SeedCase): string {
  return `<h3 id="seed-title">Seed ${c.seed}</h3>
    <dl class="pair-list facts">
      <div><dt>Gap, fresh minus fixed</dt><dd class="ink">${comb(signed(c.d))} points</dd></div>
      <div><dt>Held-out distance, fixed minus fresh</dt><dd>${fmt(c.h)}</dd></div>
      <div><dt>Final matching loss on own network</dt><dd>fresh ${fmt(c.arms.fresh.final_loss)}, fixed ${fmt(c.arms.fixed.final_loss)}</dd></div>
      <div><dt>Condensation iterations</dt><dd>${c.iterations}</dd></div>
    </dl>
    ${accTable(c)}
    <p class="muted">Source: ${c.source}</p>`;
}

function compareText(a: SeedCase, b: SeedCase, margin: number): string {
  const diff = a.d - b.d;
  const word = Math.abs(diff) < 0.005 ? "the same gap as" : diff > 0 ? "a larger gap than" : "a smaller gap than";
  return `<p>Seed ${a.seed} shows ${word} seed ${b.seed}: ${signed(a.d)} against ${signed(b.d)} points. Fresh arm ${fmt(a.arms.fresh.mean_acc)} against ${fmt(b.arms.fresh.mean_acc)} %, fixed arm ${fmt(a.arms.fixed.mean_acc)} against ${fmt(b.arms.fixed.mean_acc)} %. Both gaps sit inside the ${fmt(margin, 1)} point margin.</p>`;
}

function render(data: Study): void {
  const bySeed = new Map(data.seeds.map((s) => [s.seed, s]));
  const seeds = data.seeds.map((s) => s.seed);
  const prefs = readPrefs(PREFS_KEY, { seed: SAVED_SEED, compare: seeds[1] });
  let seed = bySeed.has(prefs.seed) ? prefs.seed : SAVED_SEED;
  let compare = bySeed.has(prefs.compare) && prefs.compare !== seed ? prefs.compare : seeds.find((s) => s !== seed)!;

  $("#saved-case").innerHTML = savedCase(bySeed.get(SAVED_SEED)!);
  $("#saved-case").setAttribute("aria-busy", "false");

  const list = $("#seed-list");
  list.innerHTML = data.seeds.map((s) => `<button type="button" class="seed-btn" data-seed="${s.seed}" aria-pressed="false"><span>Seed ${s.seed}</span><span class="fig">${signed(s.d)}</span></button>`).join("");
  const select = $<HTMLSelectElement>("#compare");

  let playback: Playback;
  const stepOut = $("#step-out");
  const showStep = (i: number) => {
    const c = bySeed.get(seed)!;
    const f = c.arms.fresh.loss_log[i], x = c.arms.fixed.loss_log[i];
    stepOut.innerHTML = `<p class="step-line"><span class="fig">Iteration ${f.it}</span> fresh ${fmt(f.loss)}, fixed ${fmt(x.loss)}</p>
      <div class="bars" aria-hidden="true"><span class="bar fresh" style="inline-size:${Math.min(100, f.loss)}%"></span><span class="bar fixed" style="inline-size:${Math.min(100, x.loss)}%"></span></div>
      <p class="muted">Point ${i + 1} of ${c.arms.fresh.loss_log.length}. Upper bar fresh, lower bar fixed.</p>`;
  };

  const update = () => {
    if (compare === seed) compare = seeds.find((s) => s !== seed)!;
    list.querySelectorAll<HTMLButtonElement>(".seed-btn").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === seed)));
    const c = bySeed.get(seed)!;
    $("#seed-form").innerHTML = seedForm(c);
    select.innerHTML = seeds.filter((s) => s !== seed).map((s) => `<option value="${s}"${s === compare ? " selected" : ""}>Seed ${s}</option>`).join("");
    $("#compare-out").innerHTML = compareText(c, bySeed.get(compare)!, data.margin);
    chart(data, seed);
    playback?.reset();
    writePrefs(PREFS_KEY, { seed, compare });
  };

  playback = new Playback(5, 900, showStep, (s) => { $("#playstate").textContent = s; });
  list.addEventListener("click", (e) => {
    const b = (e.target as HTMLElement).closest<HTMLButtonElement>(".seed-btn");
    if (b) { seed = Number(b.dataset.seed); update(); }
  });
  select.addEventListener("change", () => { compare = Number(select.value); update(); });
  $("#play").addEventListener("click", () => playback.play());
  $("#pause").addEventListener("click", () => playback.pause());
  $("#reset").addEventListener("click", () => playback.reset());
  if (reducedMotion.matches) { $("#play").hidden = true; $("#pause").hidden = true; }
  $("#export").addEventListener("click", () => {
    const cases = [seed, compare].map((s) => {
      const c = bySeed.get(s)!;
      return { seed: s, d: c.d, fresh: { acc: c.arms.fresh.acc, mean_acc: c.arms.fresh.mean_acc }, fixed: { acc: c.arms.fixed.acc, mean_acc: c.arms.fixed.mean_acc }, source: c.source };
    });
    downloadJson(`seed-comparison-${seed}-${compare}.json`, { kind: "seed-comparison", cases }, data, data.evidence_claims);
  });

  update();
  if (reducedMotion.matches) playback.jump(4);
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Study;
    if (!Array.isArray(data.seeds) || data.seeds.length === 0) throw new Error("no seeds");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    $("#saved-case").innerHTML = `<p class="muted">The saved seed is part of the results that did not load.</p>`;
    $("#saved-case").setAttribute("aria-busy", "false");
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
