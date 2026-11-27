// Simulation environment + visualization. Controller decisions come only from the C back-end (/api/cmd).
'use strict';
const N = 10;
const DIRS = ['N', 'E', 'S', 'W'];
const DV = [[0, -1], [1, 0], [0, 1], [-1, 0]];
const MAX_TICKS = 100;
const $ = (id) => document.getElementById(id);
const key = (x, y) => x + ',' + y;

let scenario = null;   // active scenario definition
let env = null;        // environment state (map + RVC pose)
let session = null;    // back-end session id
let history = [];      // snapshots, index = tick
let view = 0;          // tick shown
let timer = null;
let busy = false;

function allScenarios() {
  let custom = [];
  try { custom = JSON.parse(localStorage.getItem('rvcCustom') || '[]'); } catch (e) { custom = []; }
  return window.SCENARIOS.concat(custom);
}

function blocked(x, y) { return x < 0 || y < 0 || x >= N || y >= N || env.obstacles.has(key(x, y)); }

function sensors() {
  const d = env.dir;
  const f = DV[d], l = DV[(d + 3) % 4], r = DV[(d + 1) % 4];
  return {
    front: blocked(env.x + f[0], env.y + f[1]),
    left: blocked(env.x + l[0], env.y + l[1]),
    right: blocked(env.x + r[0], env.y + r[1]),
    dust: env.dust.has(key(env.x, env.y)),
  };
}

async function api(url, body) {
  const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) });
  return r.json();
}

function validate(s) {
  const [x, y] = s.start;
  if (x < 0 || y < 0 || x >= N || y >= N) return 'RVC start is outside the grid';
  if (s.obstacles.some(([a, b]) => a === x && b === y)) return 'RVC start overlaps an obstacle';
  if (!DIRS.includes(s.dir)) return 'Invalid initial direction';
  if (s.ticks > MAX_TICKS) return 'Scenario exceeds 100 ticks';
  return null;
}

async function load(s) {
  stop();
  const err = validate(s);
  if (err) { $('editMsg').textContent = 'Invalid map: ' + err; $('editMsg').className = 'msg bad'; return false; }
  scenario = JSON.parse(JSON.stringify(s));
  env = {
    x: s.start[0], y: s.start[1], dir: DIRS.indexOf(s.dir), turnDir: null, turnCount: 0,
    obstacles: new Set(s.obstacles.map(([a, b]) => key(a, b))),
    dust: new Set(s.dust.map(([a, b]) => key(a, b))),
    cleaned: new Set(), lastFront: false, collisions: 0, dustCleaned: 0,
  };
  const res = await api('/api/session');
  session = res.id;
  history = [makeSnapshot(0, sensors(), res.state, null, [])];
  view = 0;
  renderAll();
  return true;
}

function makeSnapshot(tick, sens, ctrl, move, interrupts) {
  return {
    tick, x: env.x, y: env.y, dir: DIRS[env.dir], turnCount: env.turnCount, turnDir: env.turnDir,
    sensors: sens, interrupts, ctrl, move,
    obstacles: [...env.obstacles], dust: [...env.dust], cleaned: [...env.cleaned],
    collisions: env.collisions, dustCleaned: env.dustCleaned,
  };
}

async function step() {
  if (busy || !scenario) return;
  const tick = history.length - 1;
  if (tick >= Math.min(scenario.ticks, MAX_TICKS)) { stop(); return; }
  busy = true;
  const sens = sensors();
  const cmds = [];
  const interrupts = [];
  if (sens.front !== env.lastFront) {          // front sensor raises an interrupt on change (REQ-08)
    cmds.push('F ' + (sens.front ? 1 : 0));
    interrupts.push(sens.front ? 'front=1' : 'front=0');
    env.lastFront = sens.front;
  }
  cmds.push(`T ${+sens.left} ${+sens.right} ${+sens.dust}`);
  const res = await api('/api/cmd', { id: session, cmds });
  const ctrl = res.out[res.out.length - 1];
  const move = applyOutputs(ctrl);
  history.push(makeSnapshot(tick + 1, sens, ctrl, move, interrupts));
  view = history.length - 1;
  busy = false;
  renderAll();
  if (history.length - 1 >= Math.min(scenario.ticks, MAX_TICKS)) stop();
}

function applyOutputs(ctrl) {
  const here = key(env.x, env.y);
  if (ctrl.clean !== 'clean_off') {
    env.cleaned.add(here);
    if (env.dust.delete(here)) env.dustCleaned++;
  }
  let result = '';
  if (ctrl.direction === 'Forward' || ctrl.direction === 'Backward') {
    env.turnDir = null; env.turnCount = 0;
    const s = ctrl.direction === 'Forward' ? 1 : -1;
    const nx = env.x + s * DV[env.dir][0], ny = env.y + s * DV[env.dir][1];
    if (blocked(nx, ny)) { env.collisions++; result = ctrl.direction + ' blocked (no move)'; }
    else { env.x = nx; env.y = ny; result = ctrl.direction + ' → (' + nx + ',' + ny + ')'; }
  } else {
    if (env.turnDir !== ctrl.direction) { env.turnDir = ctrl.direction; env.turnCount = 0; }
    env.turnCount++;
    result = ctrl.direction + ' ' + env.turnCount + '/3';
    if (env.turnCount === 3) {
      env.dir = (env.dir + (ctrl.direction === 'Turn Left' ? 3 : 1)) % 4;
      env.turnCount = 0; env.turnDir = null;
      result += ' → heading ' + DIRS[env.dir];
    }
  }
  return result;
}

function run() {
  if (timer || !scenario) return;
  const loop = async () => { await step(); if (timer) timer = setTimeout(loop, 820 - Number($('speed').value)); };
  timer = setTimeout(loop, 0);
}
function stop() { if (timer) clearTimeout(timer); timer = null; }

function renderGrid(s) {
  const g = $('grid');
  g.innerHTML = '';
  const obs = new Set(s.obstacles), dust = new Set(s.dust), cl = new Set(s.cleaned);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const c = document.createElement('div');
    c.className = 'cell' + (obs.has(key(x, y)) ? ' obs' : '') + (cl.has(key(x, y)) ? ' cleaned' : '')
      + (scenario && x === scenario.start[0] && y === scenario.start[1] ? ' start' : '');
    c.dataset.x = x; c.dataset.y = y;
    if (!obs.has(key(x, y))) c.textContent = x + ',' + y;
    if (dust.has(key(x, y))) { const d = document.createElement('div'); d.className = 'dustdot'; c.appendChild(d); }
    if (x === s.x && y === s.y) {
      const r = document.createElement('div');
      const clean = s.ctrl ? s.ctrl.clean : 'clean_on';
      r.className = 'rvc' + (clean === 'clean_off' ? ' off' : clean === 'clean_up' ? ' up' : '');
      const sign = s.turnDir === 'Turn Left' ? -1 : 1;
      r.style.transform = `rotate(${DIRS.indexOf(s.dir) * 90 + sign * 30 * (s.turnCount || 0)}deg)`;
      c.appendChild(r);
    }
    c.addEventListener('click', () => editCell(x, y));
    g.appendChild(c);
  }
}

function b(v) { return v ? '<span class="hl">1</span>' : '0'; }

function renderInspector(s) {
  const c = s.ctrl || {};
  const rows = [
    ['Tick', s.tick], ['Position (x, y)', `(${s.x}, ${s.y})`], ['Heading', s.dir + (s.turnCount ? ` (turn ${s.turnCount}/3)` : '')],
    ['Previous state', c.previousState], ['Controller state', `<span class="hl">${c.state}</span>`], ['Transition / event', c.event + (c.turnStart ? ' · Turn Start' : '') + (c.turnComplete && String(c.previousState).startsWith('Turning') ? ' · TurnComplete' : '')],
    ['Front sensor (latched)', b(c.front)], ['Interrupt this tick', s.interrupts.join(', ') || '—'],
    ['Left sensor', b(c.left)], ['Right sensor', b(c.right)], ['Dust sensor', b(c.dust)],
    ['Avoidance option', `front_blocked=${c.frontBlocked}, ${c.sideOption}`],
    ['Motor output (Direction)', `<span class="hl">${c.direction}</span>`], ['Cleaner output (Clean)', `<span class="hl">${c.clean}</span>`],
    ['Turn timer', c.turnTimer], ['Power-up timer / active', `${c.powerUpTimer} / ${c.powerUpActive}`],
    ['Movement result', s.move || '—'], ['Collisions · dust cleaned', `${s.collisions} · ${s.dustCleaned}`],
  ];
  const half = Math.ceil(rows.length / 2);
  const col = (rs) => '<table class="kv">' + rs.map(([k, v]) => `<tr><td>${k}</td><td>${v}</td></tr>`).join('') + '</table>';
  $('inspector').outerHTML = `<div id="inspector" class="kvgrid">${col(rows.slice(0, half))}${col(rows.slice(half))}</div>`;
}

function renderScenario() {
  const s = scenario;
  $('scenarioPanel').innerHTML = `<h2>${s.id} · ${s.name}</h2>
    <div>Start (${s.start}) ${s.dir} · obstacles ${s.obstacles.length} · dust ${s.dust.length} · max ${s.ticks} ticks</div>
    <div>${(s.functions || []).map((f) => `<span class="badge">${f} ${window.FUNCTIONS[f] || ''}</span>`).join('')}</div>
    <div>${(s.reqs || []).map((r) => `<span class="badge">${r}</span>`).join('')}</div>
    <p class="expected"><b>Expected:</b> ${s.expected || '—'}</p>`;
}

function renderHistory() {
  const head = '<tr><th>Tick</th><th>Pos</th><th>Hdg</th><th>F L R D</th><th>Int.</th><th>State</th><th>Event</th><th>Direction</th><th>Clean</th><th>TurnT</th><th>PowT</th><th>Move</th></tr>';
  const rows = history.map((s) => {
    const c = s.ctrl || {};
    return `<tr data-t="${s.tick}" class="${s.tick === view ? 'cur' : ''}"><td>${s.tick}</td><td>(${s.x},${s.y})</td><td>${s.dir}</td>
      <td>${+!!c.front} ${+!!c.left} ${+!!c.right} ${+!!c.dust}</td><td>${s.interrupts.join(' ')}</td><td>${c.state}</td><td>${c.event}</td>
      <td>${c.direction}</td><td>${c.clean}</td><td>${c.turnTimer}</td><td>${c.powerUpTimer}</td><td>${s.move || ''}</td></tr>`;
  }).join('');
  $('history').innerHTML = head + rows;
  $('history').querySelectorAll('tr[data-t]').forEach((tr) => tr.addEventListener('click', () => { view = Number(tr.dataset.t); renderAll(); }));
  const cur = $('history').querySelector('tr.cur');
  if (cur) cur.scrollIntoView({ block: 'nearest' });
}

function renderAll() {
  const s = history[view];
  renderGrid(s);
  renderInspector(s);
  renderScenario();
  renderHistory();
  $('tickLabel').textContent = `Tick ${s.tick} / ${Math.min(scenario.ticks, MAX_TICKS)}` + (view < history.length - 1 ? ' (history view)' : '');
}

// ---------- map editing ----------
function editCell(x, y) {
  if (!$('editMode').checked || !scenario) return;
  const tool = $('tool').value;
  const has = (arr) => arr.findIndex(([a, c]) => a === x && c === y);
  const s = scenario;
  if (tool === 'obstacle' && has(s.obstacles) < 0) s.obstacles.push([x, y]);
  if (tool === 'dust' && has(s.dust) < 0) s.dust.push([x, y]);
  if (tool === 'start') { s.start = [x, y]; s.dir = $('startDir').value; }
  if (tool === 'erase') { const i = has(s.obstacles); if (i >= 0) s.obstacles.splice(i, 1); const j = has(s.dust); if (j >= 0) s.dust.splice(j, 1); }
  s.id = s.id.startsWith('CUSTOM') ? s.id : 'CUSTOM-' + Date.now().toString(36);
  s.name = s.name.startsWith('Custom') ? s.name : 'Custom map (from ' + s.name + ')';
  s.expected = 'User-defined map — evaluate manually.';
  load(s).then((ok) => { if (ok) { $('editMsg').textContent = 'Map updated, simulation reset.'; $('editMsg').className = 'msg'; } });
}

function fillSelect(selectId) {
  const sel = $('scenario');
  sel.innerHTML = allScenarios().map((s) => `<option value="${s.id}">${s.id} — ${s.name}</option>`).join('');
  if (selectId) sel.value = selectId;
}

function bind() {
  $('scenario').addEventListener('change', () => load(allScenarios().find((s) => s.id === $('scenario').value)));
  $('btnStart').onclick = run;
  $('btnPause').onclick = stop;
  $('btnStep').onclick = () => { stop(); if (view < history.length - 1) { view++; renderAll(); } else step(); };
  $('btnBack').onclick = () => { stop(); if (view > 0) { view--; renderAll(); } };
  $('btnReset').onclick = () => load(allScenarios().find((s) => s.id === scenario.id) || scenario);
  $('btnRestart').onclick = async () => { await $('btnReset').onclick(); run(); };
  $('btnClear').onclick = () => {
    scenario.obstacles = []; scenario.dust = [];
    if (!scenario.id.startsWith('CUSTOM')) { scenario.id = 'CUSTOM-' + Date.now().toString(36); scenario.name = 'Custom map'; scenario.expected = 'User-defined map — evaluate manually.'; }
    load(scenario);
  };
  $('btnSaveMap').onclick = () => {
    const list = JSON.parse(localStorage.getItem('rvcCustom') || '[]').filter((s) => s.id !== scenario.id);
    list.push(scenario);
    localStorage.setItem('rvcCustom', JSON.stringify(list));
    fillSelect(scenario.id);
    $('editMsg').textContent = 'Saved as ' + scenario.id;
  };
  $('btnSaveEval').onclick = async () => {
    const v = document.querySelector('input[name=verdict]:checked');
    if (!v) { $('evalMsg').textContent = 'Select PASS / FAIL / INCONCLUSIVE'; return; }
    const r = await api('/api/result', { scenario: scenario.id, verdict: v.value, evaluator: $('evaluator').value, observations: $('observations').value, ticks: history.length - 1, savedAt: new Date().toISOString() });
    $('evalMsg').textContent = 'Saved: ' + r.saved;
  };
  $('btnExport').onclick = exportTrace;
}

async function exportTrace() {
  const r = await api('/api/trace', { scenario: scenario.id, definition: scenario, trace: history });
  $('evalMsg').textContent = 'Trace saved: ' + r.saved;
  return r;
}

// URL parameters (used for reproducible screenshots): ?scenario=ST-04&run=12&view=8&export=1
async function main() {
  bind();
  const p = new URLSearchParams(location.search);
  const id = p.get('scenario') || 'ST-01';
  fillSelect(id);
  // ?def=<URI-encoded scenario JSON> loads an arbitrary map (e.g. a previous scenario version)
  const def = p.get('def') ? JSON.parse(p.get('def')) : null;
  if (def) { $('scenario').insertAdjacentHTML('afterbegin', `<option value="${def.id}">${def.id} — ${def.name}</option>`); $('scenario').value = def.id; }
  await load(def || allScenarios().find((s) => s.id === id) || window.SCENARIOS[0]);
  const runTo = p.get('run') === 'all' ? scenario.ticks : Number(p.get('run') || 0);
  while (history.length - 1 < runTo && history.length - 1 < scenario.ticks) await step();
  if (p.get('view') !== null) { view = Math.min(Number(p.get('view')), history.length - 1); renderAll(); }
  if (p.get('export')) await exportTrace();
  window.__ready = true;
}
main();
