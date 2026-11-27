// Renders every Mermaid block of the SA/SD artifacts to PNG (report/diagrams/<name>.png).
// Usage (from repo root): node report/tools/render_diagrams.js
const fs = require('fs');
const path = require('path');
const puppeteer = require('puppeteer-core');

const ROOT = path.resolve(__dirname, '..', '..');
const ART = path.join(ROOT, 'sasd', 'artifacts');
const OUT = path.join(ROOT, 'report', 'diagrams');
const CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const MERMAID = fs.readFileSync(path.join(__dirname, 'node_modules', 'mermaid', 'dist', 'mermaid.min.js'), 'utf8');

const SOURCES = [
  ['SA/context_diagram.md', ['context']],
  ['SA/DFD/dfd_level_0.md', ['dfd0']],
  ['SA/DFD/dfd_level_1.md', ['dfd1']],
  ['SA/DFD/dfd_level_2.md', ['dfd2_p1', 'dfd2_p2', 'dfd2_p3']],
  ['SA/DFD/dfd_level_3.md', ['dfd3_p22', 'dfd3_p31']],
  ['SA/DFD/dfd_level_4_fsm.md', ['fsm']],
  ['SD/transform_analysis.md', ['transform']],
  ['SD/structure_chart.md', ['structure_chart']],
];

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new' });
  const page = await browser.newPage();
  await page.setViewport({ width: 2400, height: 1600, deviceScaleFactor: 2 });
  for (const [file, names] of SOURCES) {
    const md = fs.readFileSync(path.join(ART, file), 'utf8');
    const blocks = [...md.matchAll(/```mermaid\n([\s\S]*?)```/g)].map((m) => m[1]);
    for (let i = 0; i < names.length; i++) {
      const html = `<!doctype html><html><head><meta charset="utf-8"><style>
        body{margin:0;background:#fff;font-family:"Malgun Gothic","Segoe UI",sans-serif}
        #d{display:inline-block;padding:16px}</style></head><body><div id="d"></div>
        <script>${MERMAID}</script><script>
        mermaid.initialize({startOnLoad:false, theme:'neutral', fontFamily:'Malgun Gothic, Segoe UI, sans-serif',
          flowchart:{htmlLabels:true, useMaxWidth:false, nodeSpacing:40, rankSpacing:55, curve:'basis'},
          state:{useMaxWidth:false}, themeVariables:{fontSize:'17px'}});
        mermaid.render('g', ${JSON.stringify(blocks[i])}).then(r=>{document.getElementById('d').innerHTML=r.svg;window.__done=true})
          .catch(e=>{document.title='ERR '+e;window.__done=true});
        </script></body></html>`;
      await page.setContent(html, { waitUntil: 'load' });
      await page.waitForFunction('window.__done === true');
      const title = await page.title();
      if (title.startsWith('ERR')) { console.error(names[i], title); continue; }
      const el = await page.$('#d');
      await el.screenshot({ path: path.join(OUT, names[i] + '.png') });
      const box = await el.boundingBox();
      console.log(names[i], Math.round(box.width), 'x', Math.round(box.height));
    }
  }
  await browser.close();
})();
