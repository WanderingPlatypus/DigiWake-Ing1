// Convertit modules_logiciels.html en PDF A4 (Chromium / Playwright)
//   node pdf.js <dossier>   (contient modules_logiciels.html)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const dir = path.resolve(process.argv[2]);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + path.join(dir, 'modules_logiciels.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({
    path: path.join(dir, 'DigiWake_modules_logiciels.pdf'), format: 'A4', printBackground: true,
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#777">DigiWake · Modules logiciels · <span class="pageNumber"></span>/<span class="totalPages"></span></div>',
    margin: { top: '14mm', bottom: '16mm', left: '14mm', right: '14mm' }
  });
  await browser.close();
})();
