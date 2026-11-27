// Runs every system-test scenario in headless Chrome against the running simulator (node sasd/simulator/server.js)
// and exports the full tick trace to sasd/artifacts/SystemTest/traces/ST-xx.json.
// Usage: node report/tools/run_scenarios.js
const puppeteer = require('puppeteer-core');
const CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const BASE = process.env.SIM_URL || 'http://localhost:8080';

(async () => {
  const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new' });
  const page = await browser.newPage();
  for (let i = 1; i <= 20; i++) {
    const id = 'ST-' + String(i).padStart(2, '0');
    await page.goto(`${BASE}/?scenario=${id}&run=all&export=1`);
    await page.waitForFunction('window.__ready === true', { timeout: 60000 });
    const last = await page.evaluate(() => document.getElementById('tickLabel').textContent);
    console.log(id, last);
  }
  await browser.close();
})();
