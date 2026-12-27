// Uso: node render.js <url> <pasta_saida> <ficheiro_tempos.json> [largura altura] [indice_inicial]
// Abre a cena num Chromium sem ecra (WebGL por software) e grava um JPG por instante.
// Por defeito 1080x1920 (Reels). Os episodios usam 1920x1080 e varios processos em paralelo (indice_inicial).
const { chromium } = require('playwright');
const fs = require('fs');
const [, , url, out, tempos, lw, lh, ini] = process.argv;
const width = +(lw || 1080), height = +(lh || 1920), off = +(ini || 0);
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width, height }, deviceScaleFactor: +(process.env.ESCALA || 1) });
  p.on('pageerror', e => { console.log('ERRO', e.message); process.exitCode = 1; });
  p.on('console', m => { if (m.type() === 'error') console.log('consola:', m.text()); });
  await p.goto(url);
  await p.waitForFunction('window.READY', null, { timeout: 120000 });
  await p.evaluate(() => document.fonts.ready);
  const ts = JSON.parse(fs.readFileSync(tempos));
  const t0 = Date.now();
  for (let i = 0; i < ts.length; i++) {
    await p.evaluate(t => setT(t), ts[i]);
    await p.screenshot({ path: `${out}/${String(i + off).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 93 });
    if ((i + 1) % 150 === 0) console.log(`${i + 1}/${ts.length} (${((Date.now() - t0) / (i + 1)).toFixed(0)} ms/quadro)`);
  }
  await b.close();
})();
