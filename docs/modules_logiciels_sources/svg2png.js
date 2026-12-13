// Convertit chaque .svg du dossier en .png (x2) avec Chromium (Playwright)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const dir = process.argv[2], outDir = process.argv[3] || dir;
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 2 });
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.svg')).sort()) {
    const svg = fs.readFileSync(path.join(dir, f), 'utf8');
    await page.setContent(`<html><body style="margin:0">${svg}</body></html>`);
    await page.evaluate(() => document.fonts.ready);
    const el = await page.$('svg');
    await el.screenshot({ path: path.join(outDir, f.replace('.svg', '.png')) });
  }
  await browser.close();
})();
