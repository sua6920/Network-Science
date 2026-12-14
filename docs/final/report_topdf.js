const { chromium } = require('playwright');
const [,, html, pdf] = process.argv;
(async () => { const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + html, { waitUntil: 'networkidle' });
  await p.pdf({ path: pdf, format: 'A4', margin:{top:'14mm',bottom:'14mm',left:'14mm',right:'14mm'}, printBackground: true, displayHeaderFooter: true, headerTemplate:'<span></span>', footerTemplate:'<div style="font-size:8px;width:100%;text-align:center;color:#888"><span class="pageNumber"></span></div>' });
  await b.close(); })();
