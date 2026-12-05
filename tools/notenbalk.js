// Leest de gegraveerde notenbalk (OSMD/showscore, #tone-staff) uit de meezing-pagina's
// en bewaart hem als SVG in notenbalk/<naam>.svg, zodat de PDF dezelfde mooie
// notatie krijgt als de website (build.py roept dit aan; svglib zet het in de PDF).
//   node tools/notenbalk.js notenbalk docs/psalmen/psalm1.html ...
// Vereist Playwright (NODE_PATH naar de globale node_modules als het daar staat).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
(async () => {
  const [, , outdir, ...files] = process.argv;
  fs.mkdirSync(outdir, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage();
  for (const f of files) {
    await page.goto('file://' + path.resolve(f));
    try {
      await page.waitForSelector('#tone-staff svg', { timeout: 20000 });
    } catch (e) {
      console.log('geen notenbalk:', f);
      continue;
    }
    await page.waitForTimeout(200);
    const svg = await page.$eval('#tone-staff svg', s => {
      const c = s.cloneNode(true);
      c.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
      return c.outerHTML;
    });
    fs.writeFileSync(path.join(outdir, path.basename(f, '.html') + '.svg'), svg + '\n');
  }
  await browser.close();
})();
