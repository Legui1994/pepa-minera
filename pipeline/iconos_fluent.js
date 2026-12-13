// Renderiza íconos de @iconify-json/fluent-emoji (MIT) a PNG 600x600 transparente, igual que assets/icons/fluent.
// Uso: npm pack @iconify-json/fluent-emoji@1.2.7 && tar xzf *.tgz
//      node pipeline/iconos_fluent.js package/icons.json assets/icons/fluent nombre1 nombre2 ...
const fs = require('fs');
const { chromium } = require('playwright');
const [,, jsonPath, outDir, ...names] = process.argv;
const d = JSON.parse(fs.readFileSync(jsonPath, 'utf8'));
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 600, height: 600 }, deviceScaleFactor: 1 });
  for (const n of names) {
    const ic = d.icons[n]; if (!ic) { console.log('falta', n); continue; }
    const w = ic.width || d.width || 16, h = ic.height || d.height || 16;
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600" viewBox="0 0 ${w} ${h}">${ic.body}</svg>`;
    await p.setContent(`<html><body style="margin:0;background:transparent">${svg}</body></html>`);
    await p.locator('svg').screenshot({ path: `${outDir}/${n}.png`, omitBackground: true });
    console.log('ok', n);
  }
  await b.close();
})();
