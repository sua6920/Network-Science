const { chromium } = require('playwright');
const k = 1.33333;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1650, height: 2890 }, deviceScaleFactor: 3 });
  await p.goto('file:///home/user/network-science/outputs/run_v2_seed42_20261211_155144_914058/probe1_analysis/core_events_1-1000.svg');
  const [x0,x1,y0,y1] = process.argv.slice(2).map(Number);
  await p.screenshot({ path: process.argv[6], clip: { x: x0*k, y: y0*k, width: (x1-x0)*k, height: (y1-y0)*k }, timeout: 120000 }); await b.close();
})();
