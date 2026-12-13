const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file:///home/user/notice/notice.html');
  await p.pdf({ path: '/home/user/notice/notice.pdf', format: 'A4', printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: true, headerTemplate: '<div></div>',
    footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#888;font-family:Helvetica">DigiWake · Mode d\'emploi · page <span class="pageNumber"></span> / <span class="totalPages"></span></div>' });
  await b.close();
})();
