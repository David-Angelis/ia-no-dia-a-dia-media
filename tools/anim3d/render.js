// Uso: node render.js <url> <pasta_saida> <ficheiro_tempos.json>
// Abre a cena num Chromium sem ecra (WebGL por software) e grava um JPG por instante.
const { chromium } = require('playwright');
const fs = require('fs');
const [, , url, out, tempos] = process.argv;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => { console.log('ERRO', e.message); process.exitCode = 1; });
  await p.goto(url);
  await p.waitForFunction('window.READY', null, { timeout: 120000 });
  await p.evaluate(() => document.fonts.ready);
  const ts = JSON.parse(fs.readFileSync(tempos));
  const t0 = Date.now();
  for (let i = 0; i < ts.length; i++) {
    await p.evaluate(t => setT(t), ts[i]);
    await p.screenshot({ path: `${out}/${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 93 });
    if ((i + 1) % 150 === 0) console.log(`${i + 1}/${ts.length} (${((Date.now() - t0) / (i + 1)).toFixed(0)} ms/quadro)`);
  }
  await b.close();
})();
