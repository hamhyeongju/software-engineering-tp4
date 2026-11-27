// RVC simulator back-end: serves the web UI and runs the actual C controller (build/rvc_main.exe)
// as a child process per session. No controller logic lives here or in the browser.
// Usage: node simulator/server.js   (then open http://localhost:8080)
'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');
const readline = require('readline');

const ROOT = path.resolve(__dirname, '..');
const PUBLIC = path.join(__dirname, 'public');
const EXE = process.env.RVC_EXE || path.join(ROOT, 'build', process.platform === 'win32' ? 'rvc_main.exe' : 'rvc_main');
const RESULTS = path.join(ROOT, 'artifacts', 'SystemTest', 'results');
const TRACES = path.join(ROOT, 'artifacts', 'SystemTest', 'traces');
const PORT = Number(process.env.PORT || 8080);

const sessions = new Map();

function createSession() {
  const id = Math.random().toString(36).slice(2, 10);
  const child = spawn(EXE, [], { stdio: ['pipe', 'pipe', 'inherit'] });
  const waiting = [];
  readline.createInterface({ input: child.stdout }).on('line', (line) => {
    const resolve = waiting.shift();
    if (resolve) resolve(JSON.parse(line));
  });
  const send = (cmd) => new Promise((resolve) => { waiting.push(resolve); child.stdin.write(cmd + '\n'); });
  sessions.set(id, { child, send, last: Date.now() });
  return id;
}

setInterval(() => {  // close idle sessions
  for (const [id, s] of sessions) if (Date.now() - s.last > 10 * 60 * 1000) { s.child.kill(); sessions.delete(id); }
}, 60 * 1000).unref();

function readBody(req) {
  return new Promise((resolve) => { let b = ''; req.on('data', (c) => (b += c)); req.on('end', () => resolve(b ? JSON.parse(b) : {})); });
}

function json(res, code, obj) { res.writeHead(code, { 'Content-Type': 'application/json' }); res.end(JSON.stringify(obj)); }

const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json' };

http.createServer(async (req, res) => {
  try {
    if (req.method === 'POST' && req.url === '/api/session') {
      const id = createSession();
      return json(res, 200, { id, state: await sessions.get(id).send('I') });
    }
    if (req.method === 'POST' && req.url === '/api/cmd') {
      const body = await readBody(req);
      const s = sessions.get(body.id);
      if (!s) return json(res, 404, { error: 'no session' });
      s.last = Date.now();
      const out = [];
      for (const cmd of body.cmds) out.push(await s.send(cmd));
      return json(res, 200, { out });
    }
    if (req.method === 'POST' && (req.url === '/api/result' || req.url === '/api/trace')) {
      const body = await readBody(req);
      const dir = req.url === '/api/result' ? RESULTS : TRACES;
      fs.mkdirSync(dir, { recursive: true });
      const name = String(body.scenario || 'custom').replace(/[^A-Za-z0-9_-]/g, '_') + '.json';
      fs.writeFileSync(path.join(dir, name), JSON.stringify(body, null, 2));
      return json(res, 200, { saved: path.relative(ROOT, path.join(dir, name)) });
    }
    if (req.method === 'GET' && req.url === '/api/results') {
      const all = {};
      if (fs.existsSync(RESULTS)) for (const f of fs.readdirSync(RESULTS)) all[f.replace('.json', '')] = JSON.parse(fs.readFileSync(path.join(RESULTS, f), 'utf8'));
      return json(res, 200, all);
    }
    const file = path.join(PUBLIC, decodeURIComponent(req.url.split('?')[0]) === '/' ? 'index.html' : decodeURIComponent(req.url.split('?')[0]));
    if (!file.startsWith(PUBLIC) || !fs.existsSync(file)) { res.writeHead(404); return res.end('not found'); }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
    fs.createReadStream(file).pipe(res);
  } catch (e) {
    json(res, 500, { error: String(e) });
  }
}).listen(PORT, () => console.log(`RVC simulator: http://localhost:${PORT}  (controller: ${EXE})`));
