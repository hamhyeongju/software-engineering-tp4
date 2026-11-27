// Captures simulator screens for the report (requires: node sasd/simulator/server.js running).
// Usage: node report/tools/capture_sim.js  -> report/screenshots/sim_*.png
const fs = require('fs');
const path = require('path');
const puppeteer = require('puppeteer-core');

const OUT = path.resolve(__dirname, '..', 'screenshots');
const CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const BASE = process.env.SIM_URL || 'http://localhost:8080';

const ST11_V1 = { id: 'ST-11v1', name: 'Dense obstacle field (v1, before fix)', start: [4, 4], dir: 'N',
  obstacles: [[2, 2], [6, 1], [7, 4], [1, 6], [4, 7], [8, 8], [5, 2], [2, 4]], dust: [[4, 2], [7, 6], [3, 8]], ticks: 100,
  functions: ['F1', 'F2', 'F3', 'F6', 'F7'], reqs: ['REQ-02', 'REQ-03', 'REQ-05', 'REQ-12', 'REQ-16', 'REQ-17'],
  expected: 'Avoids every obstacle, powers up on dust, never collides.' };
const ST14_V1 = { id: 'ST-14v1', name: 'Dust while backing (v1, before fix)', start: [4, 8], dir: 'N',
  obstacles: [[4, 2], [3, 3], [3, 4], [3, 5], [5, 3], [5, 4], [5, 5]], dust: [[4, 4], [4, 5]], ticks: 25,
  functions: ['F4', 'F6', 'F7', 'F10'], reqs: ['REQ-04', 'REQ-16', 'REQ-17'],
  expected: 'Dust at (4,4) gives clean_up on the way in; while backing over (4,4),(4,5) the cleaner stays clean_off (A-07).' };

const SHOTS = [
  ['sim_ST-02', 'scenario=ST-02&run=5'],
  ['sim_ST-03', 'scenario=ST-03&run=5'],
  ['sim_ST-04', 'scenario=ST-04&run=8'],
  ['sim_ST-05', 'scenario=ST-05&run=4'],
  ['sim_ST-11', 'scenario=ST-11&run=15'],
  ['sim_ST-11v1', 'def=' + encodeURIComponent(JSON.stringify(ST11_V1)) + '&run=60'],
  ['sim_ST-14', 'scenario=ST-14&run=6'],
  ['sim_ST-14v1', 'def=' + encodeURIComponent(JSON.stringify(ST14_V1)) + '&run=7'],
  ['sim_ST-20', 'scenario=ST-20&run=20'],
  ['sim_ST-10', 'scenario=ST-10&run=100'],
];

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new' });
  const page = await browser.newPage();
  await page.setViewport({ width: 1180, height: 1000, deviceScaleFactor: 2 });
  for (const [name, q] of SHOTS) {
    await page.goto(`${BASE}/?${q}`);
    await page.waitForFunction('window.__ready === true', { timeout: 60000 });
    const main = await page.$('main');
    const box = await main.boundingBox();
    const hist = await page.$('.history');
    const hb = await hist.boundingBox();
    // grid + inspector + top of history (current tick row is scrolled into view)
    await page.screenshot({ path: path.join(OUT, name + '.png'), clip: { x: 0, y: 0, width: box.width + 36, height: hb.y + 150 } });
    console.log(name);
  }
  await browser.close();
})();
