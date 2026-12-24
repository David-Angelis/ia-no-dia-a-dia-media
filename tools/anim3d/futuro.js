// Cenario «futuro» dos episodios 3D (campo "cenario": "futuro" no episodio.json).
// Estacao orbital com a Terra a janela, ecra holografico e hologramas 3D no lugar dos paineis ilustrados.
// Usado por episodio.html; tudo depende so do instante t (render em paralelo, sem estado).
// Paineis: terminal ("chave": palavras a destacar), titulo, texto. "holo": globo, computador, flores, sofa,
//   sala (a secretaria e o chefe que sai; "sai": segundos, por omissao na 2.a fala do painel), mascara, livro, telefone, arquivo, neve; o nucleo da ELIZA aparece nos terminais e com "holo": "eliza".
import * as THREE from 'three';

let EY = 3.75; const EZ = -2.6, EW = 7.2, EH = 3.9;
const CIANO = '#5CE1FF', LIMA = '#D7FF3A', BRANCO = '#F2F6FF', NOITE = '#0A1238';
const CW = 1280, CH = Math.round(CW * EH / EW);
const cl = x => Math.max(0, Math.min(1, x)), ease = x => 1 - Math.pow(1 - cl(x), 3);
function acaso(s) { return () => { s = (s * 16807) % 2147483647; return s / 2147483647 } }

export async function criar({ sc, TL, tex, r, hemi, sun }) {
  const V = !!TL.vertical; if (V) EY = 6.2;                        // 9:16: ecra por cima, personagens juntas por baixo
  for (const [n, w] of [['DejaVuSansMono', 400], ['DejaVuSansMono-Bold', 700]]) {
    const ff = new FontFace('Mono', `url(${n}.ttf)`, { weight: String(w) }); document.fonts.add(await ff.load());
  }
  await Promise.all([document.fonts.load('800 40px Sora'), document.fonts.load('600 40px Sora')]);

  // ---------- luz ----------
  hemi.color.set('#BFD0FF'); hemi.groundColor.set('#3A2C78'); hemi.intensity = 1.5;
  sun.color.set('#FFFFFF'); sun.intensity = 2.0; sun.position.set(2, 9, 9);
  for (const [c, x] of [['#38D6FF', -8], ['#A66BFF', 8]]) { const l = new THREE.DirectionalLight(c, 1.5); l.position.set(x, 4, -5); sc.add(l) }

  const basico = (cor, o = {}) => new THREE.MeshBasicMaterial({ color: cor, toneMapped: false, ...o });
  const luz = (cor, op) => basico(cor, { transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
  const por = (geo, mat, pai, pos = [0, 0, 0], rot) => { const m = new THREE.Mesh(geo, mat); m.position.set(...pos); if (rot) m.rotation.set(...rot); pai.add(m); return m };
  const halo = tex(256, 256, (g) => { const q = g.createRadialGradient(128, 128, 0, 128, 128, 128); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(.35, 'rgba(255,255,255,.35)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 256, 256) });
  const brilho = (cor, tam, op, pai, pos) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: halo, color: cor, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false })); s.scale.set(tam, tam, 1); s.position.set(...pos); pai.add(s); return s };

  // ---------- espaco ----------
  sc.background = tex(V ? 1080 : 1920, V ? 1920 : 1080, (g, w, h) => {
    const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#0B0F3A'); q.addColorStop(.5, '#2A1E78'); q.addColorStop(1, '#3E53C8'); g.fillStyle = q; g.fillRect(0, 0, w, h);
    const rnd = acaso(11);
    for (const [x, y, rr, c] of [[380, 260, 460, '150,80,255'], [1480, 200, 520, '40,170,255'], [960, 80, 380, '255,90,190']]) { const n = g.createRadialGradient(x * w / 1920, y, 0, x * w / 1920, y, rr); n.addColorStop(0, `rgba(${c},.34)`); n.addColorStop(1, `rgba(${c},0)`); g.fillStyle = n; g.fillRect(0, 0, w, h) }
    for (let i = 0; i < 420; i++) { g.fillStyle = `rgba(255,255,255,${.25 + rnd() * .75})`; g.beginPath(); g.arc(rnd() * w, rnd() * h * .8, .6 + rnd() * rnd() * 2.6, 0, 7); g.fill() }
  });
  const mapa = tex(2048, 1024, (g, w, h) => {
    g.fillStyle = '#2F7BFF'; g.fillRect(0, 0, w, h); const rnd = acaso(29);
    for (let c = 0; c < 26; c++) { const x = rnd() * w, y = h * (.12 + rnd() * .7); for (let k = 0; k < 16; k++) { g.fillStyle = k % 5 ? '#4FC98A' : '#7BE0A0'; g.beginPath(); g.ellipse(x + (rnd() - .5) * 210, y + (rnd() - .5) * 130, 18 + rnd() * 48, 12 + rnd() * 32, rnd() * 3, 0, 7); g.fill() } }
    for (let c = 0; c < 70; c++) { g.fillStyle = 'rgba(255,255,255,.6)'; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 40 + rnd() * 120, 6 + rnd() * 12, 0, 0, 7); g.fill() }
  });
  const terra = por(new THREE.SphereGeometry(26, 96, 64), basico('#FFFFFF', { map: mapa }), sc, [7, -18.5, -50]);
  const FRES = (cor, forca, pot, extra = '') => new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.FrontSide,
    uniforms: { c: { value: new THREE.Color(cor) }, f: { value: forca }, a: { value: 1 }, t: { value: 0 } },
    vertexShader: 'varying vec3 n,v,w;void main(){vec4 m=modelViewMatrix*vec4(position,1.);w=(modelMatrix*vec4(position,1.)).xyz;n=normalize(normalMatrix*normal);v=normalize(-m.xyz);gl_Position=projectionMatrix*m;}',
    fragmentShader: `varying vec3 n,v,w;uniform vec3 c;uniform float f,a,t;void main(){float k=pow(1.-abs(dot(normalize(n),normalize(v))),${pot.toFixed(1)})*f;${extra}gl_FragColor=vec4(c*k*a,k*a);}`
  });
  const atm = por(new THREE.SphereGeometry(26.7, 96, 64), FRES('#7FD4FF', 1.5, 3), sc, [7, -18.5, -50]);
  // estacao em anel e naves ao longe
  const anel = new THREE.Group(); anel.position.set(-23.5, 13.5, -44); anel.rotation.set(1.1, .3, 0); sc.add(anel);
  const giro = new THREE.Group(); anel.add(giro);
  por(new THREE.TorusGeometry(2.6, .28, 12, 48), basico('#C9D4FF'), giro); por(new THREE.TorusGeometry(2.6, .1, 8, 48), basico(LIMA), giro, [0, 0, .24]);
  por(new THREE.SphereGeometry(.7, 20, 14), basico('#EEF2FF'), giro);
  for (let i = 0; i < 4; i++) por(new THREE.BoxGeometry(5, .16, .16), basico('#9FB0F0'), giro, [0, 0, 0], [0, 0, i * Math.PI / 4]);
  const naves = [[9, 0, 9.5, -34, LIMA], [13, 5, 8.2, -38, CIANO], [11, 8.5, 11.5, -42, '#FFFFFF']].map(([per, des, y, z, c]) => {
    const g = new THREE.Group(); sc.add(g); por(new THREE.ConeGeometry(.16, .8, 10), basico('#FFFFFF'), g, [0, 0, 0], [0, 0, -Math.PI / 2]);
    por(new THREE.PlaneGeometry(3, .07), luz(c, .7), g, [-1.9, 0, 0]); brilho(c, .9, .9, g, [-.4, 0, 0]); return { g, per, des, y, z };
  });

  // ---------- interior da estacao ----------
  const grad = new THREE.DataTexture(new Uint8Array([120, 190, 255]), 3, 1, THREE.RedFormat); grad.minFilter = grad.magFilter = THREE.NearestFilter; grad.needsUpdate = true;
  const metal = new THREE.MeshToonMaterial({ color: '#3B4794', gradientMap: grad }), claro = new THREE.MeshToonMaterial({ color: '#5F70CC', gradientMap: grad });
  const piso = tex(1024, 1024, (g, w, h) => {
    g.fillStyle = '#1B2260'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(92,225,255,.34)'; g.lineWidth = 5; g.strokeRect(0, 0, w, h);
    g.strokeStyle = 'rgba(120,140,255,.22)'; g.lineWidth = 3; for (const k of [w / 2]) { g.beginPath(); g.moveTo(k, 0); g.lineTo(k, h); g.moveTo(0, k); g.lineTo(w, k); g.stroke() }
  });
  piso.wrapS = piso.wrapT = THREE.RepeatWrapping; piso.repeat.set(15, V ? 12 : 5);
  const chao = por(new THREE.PlaneGeometry(30, V ? 24 : 10), new THREE.MeshToonMaterial({ map: piso, gradientMap: grad }), sc, [0, 0, V ? 8.4 : 1.4], [-Math.PI / 2, 0, 0]); chao.receiveShadow = true;
  const reflexo = por(new THREE.PlaneGeometry(13, 5), luz('#4A7BFF', .5), sc, [0, .015, .6], [-Math.PI / 2, 0, 0]); reflexo.material.map = halo;
  for (const [ri, re, c, op, y] of [[4.0, 4.12, LIMA, 1, .03], [3.55, 3.6, CIANO, .8, .03], [.85, .93, CIANO, 1, .03]]) {
    const a = por(new THREE.RingGeometry(ri, re, 96), basico(c, { transparent: true, opacity: op }), sc, [0, y, ri < 1 ? -.8 : 1], [-Math.PI / 2, 0, 0]); if (ri > 1) a.scale.set(1.4, .52, 1);
  }
  por(new THREE.CylinderGeometry(.8, 1.0, .16, 48), metal, sc, [0, .08, -.8]);
  por(new THREE.BoxGeometry(30, .55, .5), metal, sc, [0, .27, -3.3]); por(new THREE.BoxGeometry(30, .05, .06), basico(CIANO), sc, [0, .46, -3.02]);
  por(new THREE.BoxGeometry(30, 1.0, .7), metal, sc, [0, V ? 11.2 : 7.35, -3.3]); por(new THREE.BoxGeometry(30, .06, .06), basico(LIMA), sc, [0, V ? 10.67 : 6.82, -2.93]);
  for (const x of [-11.2, -7.6, -4.55, 4.55, 7.6, 11.2]) {
    por(new THREE.BoxGeometry(.3, V ? 11 : 7, .5), metal, sc, [x, V ? 5.5 : 3.6, -3.35]); por(new THREE.BoxGeometry(.05, V ? 10.1 : 6.2, .04), basico(CIANO, { transparent: true, opacity: .85 }), sc, [x, V ? 5.6 : 3.65, -3.08]);
  }
  for (const sx of [-1, 1]) {                                    // consolas laterais com mini-hologramas
    const g = new THREE.Group(); g.position.set(sx * 6.2, 0, -1.7); g.rotation.y = -sx * .45; sc.add(g);
    por(new THREE.BoxGeometry(2, .95, .8), claro, g, [0, .48, 0]).castShadow = true; por(new THREE.BoxGeometry(2.1, .1, .95), metal, g, [0, 1, 0]);
    por(new THREE.BoxGeometry(1.7, .05, .03), basico(sx > 0 ? LIMA : CIANO), g, [0, .72, .42]);
    por(new THREE.PlaneGeometry(1.5, .85), luz('#FFFFFF', .8), g, [0, 1.6, 0]).material.map = tex(300, 170, (c) => {
      c.fillStyle = 'rgba(30,120,220,.35)'; c.fillRect(0, 0, 300, 170); c.strokeStyle = c.fillStyle = sx > 0 ? LIMA : CIANO; c.lineWidth = 4; c.strokeRect(4, 4, 292, 162);
      for (let i = 0; i < 9; i++) { const v = 20 + ((i * 47) % 90); c.fillRect(24 + i * 29, 145 - v, 16, v) }
    });
  }

  // ---------- ecra holografico ----------
  const can = document.createElement('canvas'); can.width = CW; can.height = CH; const g2 = can.getContext('2d');
  const et = new THREE.CanvasTexture(can); et.colorSpace = THREE.SRGBColorSpace; et.anisotropy = 8;
  const ecra = por(new THREE.PlaneGeometry(EW, EH), basico('#FFFFFF', { map: et, transparent: true, depthWrite: false }), sc, [0, EY, EZ]);
  brilho('#3E8BFF', 11, .33, sc, [0, EY, EZ - .3]);
  const quebra = (txt, max) => { const o = []; let l = ''; for (const w of txt.split(' ')) { const n = l ? l + ' ' + w : w; if (l && g2.measureText(n).width > max) { o.push(l); l = w } else l = n } if (l) o.push(l); return o };
  function moldura(t, u) {
    g2.clearRect(0, 0, CW, CH); g2.globalAlpha = 1; g2.fillStyle = 'rgba(10,22,84,.88)'; g2.beginPath(); g2.roundRect(8, 8, CW - 16, CH - 16, 26); g2.fill();
    g2.strokeStyle = 'rgba(92,225,255,.45)'; g2.lineWidth = 3; g2.stroke();
    g2.strokeStyle = CIANO; g2.lineWidth = 9; g2.lineCap = 'round'; const e = 70;
    for (const [x, y, a, b] of [[8, 8, 1, 1], [CW - 8, 8, -1, 1], [8, CH - 8, 1, -1], [CW - 8, CH - 8, -1, -1]]) { g2.beginPath(); g2.moveTo(x, y + b * e); g2.lineTo(x, y + b * 26); g2.quadraticCurveTo(x, y, x + a * 26, y); g2.lineTo(x + a * e, y); g2.stroke() }
  }
  function linhas(t) {                                           // linhas de varrimento
    g2.fillStyle = 'rgba(120,220,255,.05)'; for (let y = (t * 18) % 8; y < CH; y += 8) g2.fillRect(10, y, CW - 20, 3);
    const y = (t * .16 % 1) * CH; const q = g2.createLinearGradient(0, y - 60, 0, y); q.addColorStop(0, 'rgba(92,225,255,0)'); q.addColorStop(1, 'rgba(92,225,255,.13)'); g2.fillStyle = q; g2.fillRect(12, y - 60, CW - 24, 60);
  }
  const brilhar = (c, b) => { g2.shadowColor = c; g2.shadowBlur = b };
  function terminal(p, term, t) {
    g2.fillStyle = 'rgba(92,225,255,.16)'; g2.fillRect(12, 34, CW - 24, 62); g2.textBaseline = 'middle'; g2.textAlign = 'left';
    g2.font = '700 30px Mono'; g2.fillStyle = CIANO; g2.fillText(p.topo || 'TERMINAL', 56, 66);
    g2.textAlign = 'right'; g2.fillStyle = 'rgba(200,225,255,.8)'; g2.fillText('MEMÓRIA 1966', CW - 56, 66); g2.textAlign = 'left';
    const ls = [], max = CW * .67;
    for (const [quem, txt, ini, fim] of term) {
      if (t < ini) continue; const n = t >= fim ? txt.length : Math.floor(txt.length * (t - ini) / Math.max(.01, fim - ini)), el = quem !== 'pessoa';
      g2.font = `${el ? 700 : 400} 46px Mono`;
      // quebra sobre o texto completo, para as palavras nao saltarem de linha enquanto se escreve
      let resto = n; const todas = quebra((el ? '' : '> ') + txt, max); resto += el ? 0 : 2;
      for (const l of todas) { if (resto <= 0) break; ls.push({ l: l.slice(0, resto), el, fim, cur: t < fim && resto <= l.length }); resto -= l.length + 1 }
      ls.push(null);
    }
    let y = 160; const vis = ls.slice(-9);
    for (const o of vis) {
      if (!o) { y += 30; continue }
      g2.font = `${o.el ? 700 : 400} 46px Mono`; let x = 56;
      for (const w of o.l.split(/(?<= )/)) {
        const lw = g2.measureText(w).width, limpa = w.trim().replace(/[.,!?]/g, '').toLowerCase();
        if ((p.chave || []).includes(limpa) && t > o.fim) {
          const k = ease((t - o.fim) / .4), lc = g2.measureText(w.trim().replace(/[.,!?]/g, '')).width;
          brilhar(LIMA, 24 * k); g2.fillStyle = LIMA; g2.globalAlpha = k; g2.beginPath(); g2.roundRect(x - 8, y - 31, lc + 16, 60, 10); g2.fill(); g2.globalAlpha = 1; g2.shadowBlur = 0; g2.fillStyle = k > .5 ? NOITE : BRANCO;
        } else { g2.fillStyle = o.el ? LIMA : BRANCO; brilhar(o.el ? LIMA : CIANO, 10) }
        const pal = w.trim().replace(/[.,!?]/g, ''), marcada = g2.fillStyle === NOITE.toLowerCase();
        g2.fillText(marcada ? pal : w, x, y); g2.shadowBlur = 0;
        if (marcada && w.length > pal.length) { g2.fillStyle = o.el ? LIMA : BRANCO; g2.fillText(w.slice(pal.length), x + g2.measureText(pal).width + 8, y) }
        x += lw;
      }
      if (o.cur) { g2.fillStyle = o.el ? LIMA : BRANCO; g2.fillRect(x + 4, y - 24, 24, 46) }
      y += 62;
    }
    if (!vis.length && Math.floor(t * 3) % 2 === 0) { g2.fillStyle = BRANCO; g2.fillRect(56, 136, 24, 46) }
  }
  function textos(p, u) {
    const comHolo = p.holo && p.holo !== 'neve', k = ease(u / .5), max = CW - 140; g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.globalAlpha = k;
    const bl = []; const junta = (s, f, c, e) => { if (!s) return; g2.font = f; for (const l of quebra(s, max)) bl.push([l, f, c, e]) };
    junta(p.kicker, '800 38px Sora', LIMA, 66); junta(p.titulo || p.topo, `800 ${p.holo === 'eliza' ? 128 : comHolo ? 66 : 108}px Sora`, BRANCO, p.holo === 'eliza' ? 140 : comHolo ? 84 : 132); junta(p.sub, '600 40px Sora', CIANO, 58);
    const alt = bl.reduce((a, b) => a + b[3], 0); let y = comHolo ? 48 : CH / 2 - alt / 2;
    for (const [l, f, c, e] of bl) { g2.font = f; g2.fillStyle = c; brilhar(c === BRANCO ? '#4FA8FF' : c, 18); g2.fillText(l, CW / 2, y + e / 2 + (1 - k) * 20); y += e }
    g2.shadowBlur = 0; g2.globalAlpha = 1;
  }

  // ---------- hologramas 3D ----------
  const mats = [];
  const pele = (cor, f = 1.15) => { const m = FRES(cor, f, 1.3, 'k+=.16;k*=.82+.18*sin(w.y*70.-t*5.);'); m.side = THREE.DoubleSide; mats.push(m); return m };
  const HC = pele(CIANO), HL = pele(LIMA), HB = pele('#8FA6FF'), HR = pele('#FF8FC8');
  const tr = (cor, op = .95) => { const m = new THREE.LineBasicMaterial({ color: cor, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }); mats.push(m); m.userData.op = op; return m };
  const TC = tr(CIANO), TL_ = tr(LIMA), TF = tr(CIANO, .35), TB = tr(BRANCO);
  const ho = (geo, m, pai, pos, rot, traco, ang = 25) => { const o = por(geo, m, pai, pos, rot); if (traco) o.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, ang), traco)); return o };
  const H = {}; const novo = n => { const g = new THREE.Group(); g.position.set(0, EY - .75, -.8); g.visible = false; sc.add(g); H[n] = { g, anim: () => { } }; return g };
  const linha = (pts, m, pai) => { const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), m); pai.add(l); return l };

  { // globo: Berlim -> Boston
    const g = novo('globo'), R = 1.2, e = new THREE.Group(); g.add(e);
    ho(new THREE.SphereGeometry(R, 40, 28), HC, e); 
    const em = (lat, lon, r_ = R) => { const a = lat * Math.PI / 180, b = lon * Math.PI / 180; return new THREE.Vector3(r_ * Math.cos(a) * Math.sin(b), r_ * Math.sin(a), r_ * Math.cos(a) * Math.cos(b)) };
    for (let la = -60; la <= 60; la += 30) linha(Array.from({ length: 65 }, (_, i) => em(la, i * 5.625)), TF, e);
    for (let lo = 0; lo < 180; lo += 30) linha(Array.from({ length: 65 }, (_, i) => { const a = i * 5.625 * Math.PI / 180; return new THREE.Vector3(0, Math.sin(a) * R, Math.cos(a) * R).applyAxisAngle(new THREE.Vector3(0, 1, 0), lo * Math.PI / 180) }), TF, e);
    const A = em(52.5, 13.4), B = em(42.4, -71.1), c = A.clone().add(B).normalize().multiplyScalar(R * 1.75), curva = new THREE.QuadraticBezierCurve3(A, c, B);
    const arco = por(new THREE.TubeGeometry(curva, 60, .028, 8), basico(LIMA), e), pt = brilho(LIMA, .55, 1, e, [0, 0, 0]);
    for (const [p, nome, dx] of [[A, 'Berlim', .5], [B, 'Boston', -.52]]) {
      brilho(LIMA, .42, 1, e, p.toArray()); por(new THREE.SphereGeometry(.05, 12, 10), basico(BRANCO), e, p.toArray());
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex(256, 80, c => { c.font = '800 48px Sora'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineWidth = 10; c.strokeStyle = NOITE; c.strokeText(nome, 128, 40); c.fillStyle = BRANCO; c.fillText(nome, 128, 40) }), transparent: true, depthTest: false }));
      s.scale.set(.96, .3, 1); s.position.copy(p).multiplyScalar(1.06).add(new THREE.Vector3(dx, .1, .1)); e.add(s);
    }
    H.globo.anim = (t, u) => { e.rotation.set(.52, .5 + Math.sin(t * .35) * .16, 0); const k = cl((u - 3.2) / 3); arco.geometry.setDrawRange(0, Math.floor(60 * k) * 48); pt.position.copy(curva.getPoint(k)); pt.visible = k > 0 };
  }
  { // computador dos anos 60
    const g = novo('computador'), rolos = [], luzes = [];
    for (let k = 0; k < 4; k++) {
      const x = (k - 1.5) * 1.05; ho(new THREE.BoxGeometry(.92, 2.1, .6), HB, g, [x, 0, 0], null, TC);
      if (k % 2 === 0) for (const y of [.5, -.4]) { const w = new THREE.Group(); w.position.set(x, y, .34); g.add(w); por(new THREE.RingGeometry(.1, .34, 40), luz(CIANO, .5), w); for (let i = 0; i < 3; i++) por(new THREE.BoxGeometry(.6, .05, .02), luz(BRANCO, .9), w, [0, 0, .01], [0, 0, i * Math.PI / 3]); rolos.push(w) }
      else for (let i = 0; i < 20; i++) { const l = por(new THREE.CircleGeometry(.055, 14), basico(LIMA, { transparent: true }), g, [x - .27 + (i % 4) * .18, .7 - Math.floor(i / 4) * .32, .34]); luzes.push(l) }
    }
    H.computador.anim = t => { g.rotation.y = Math.sin(t * .4) * .22; rolos.forEach((w, i) => w.rotation.z = t * (i % 2 ? -2.4 : 3)); luzes.forEach((l, i) => l.material.opacity = (Math.floor(t * 4) + i * 7) % 5 < 2 ? 1 : .18) };
  }
  { // flores (Eliza Doolittle, vendedora de flores)
    const g = novo('flores'); ho(new THREE.ConeGeometry(.62, 1.25, 6, 1, true), HC, g, [0, -.55, 0], [Math.PI, 0, 0], TC);
    const fl = [[0, .85, 0, 1], [-.55, .62, .1, .85], [.55, .62, .1, .85], [-.28, .38, .38, .8], [.3, .36, .38, .8]].map(([x, y, z, s], i) => {
      linha([new THREE.Vector3(x * .15, -.8, 0), new THREE.Vector3(x, y, z)], TL_, g); const f = new THREE.Group(); f.position.set(x, y, z); f.scale.setScalar(s); g.add(f);
      for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3; const p = por(new THREE.SphereGeometry(.19, 18, 12), i % 2 ? HR : HL, f, [Math.cos(a) * .24, Math.sin(a) * .24, 0]); p.scale.set(1, 1, .45) }
      por(new THREE.SphereGeometry(.12, 16, 12), basico(i % 2 ? LIMA : '#FFFFFF'), f, [0, 0, .05]); return f });
    H.flores.anim = (t, u) => { g.rotation.y = Math.sin(t * .6) * .4; fl.forEach((f, i) => { const k = ease((u - .3 - i * .18) / .6); f.scale.setScalar(Math.max(.001, k * (i ? .85 : 1))); f.rotation.z = t * .3 + i }) };
  }
  { // sofa do «DOCTOR»
    const g = novo('sofa'); const cx = (w, h, d, x, y, z) => ho(new THREE.BoxGeometry(w, h, d), HC, g, [x, y, z], null, TC);
    cx(2.5, .42, .95, 0, -.45, 0); cx(2.5, .85, .28, 0, .05, -.42); cx(.32, .72, 1, -1.38, -.28, 0); cx(.32, .72, 1, 1.38, -.28, 0);
    const b = new THREE.Group(); b.position.set(.1, .92, .2); g.add(b); const sh = new THREE.Shape(); sh.absellipse(0, 0, .72, .42, 0, Math.PI * 2); 
    ho(new THREE.ExtrudeGeometry(sh, { depth: .12, bevelEnabled: false, curveSegments: 40 }), HL, b, [0, 0, 0], null, TL_, 40);
    const tri = new THREE.Shape([new THREE.Vector2(-.3, -.3), new THREE.Vector2(-.05, -.4), new THREE.Vector2(-.42, -.68)]); por(new THREE.ShapeGeometry(tri), HL, b);
    const pts = [-1, 0, 1].map(i => por(new THREE.SphereGeometry(.075, 14, 10), basico(LIMA), b, [i * .27, 0, .15]));
    H.sofa.anim = t => { g.rotation.y = -.2 + Math.sin(t * .5) * .25; g.rotation.x = .12; b.position.y = .92 + Math.sin(t * 1.6) * .05; pts.forEach((p, i) => p.position.y = Math.max(0, Math.sin(t * 5 - i * .7)) * .1) };
  }
  { // mascara humana, com engrenagens por tras: o efeito ELIZA
    const g = novo('mascara'); const m = por(new THREE.SphereGeometry(.95, 40, 30, 0, Math.PI, 0, Math.PI), HC, g); m.scale.set(.86, 1.08, .75);
    const face = new THREE.Group(); face.position.z = .6; g.add(face);
    for (const sx of [-1, 1]) { const o = por(new THREE.SphereGeometry(.13, 18, 12), basico(BRANCO), face, [sx * .3, .2, .06]); o.scale.set(1, 1.35, .4) }
    por(new THREE.TorusGeometry(.32, .04, 10, 30, Math.PI), basico(BRANCO), face, [0, -.18, .04], [0, 0, Math.PI]);
    const roda = (r_, n) => { const s = new THREE.Shape(); for (let i = 0; i <= n * 4; i++) { const a = i / (n * 4) * Math.PI * 2, q = i % 4 < 2 ? r_ : r_ * .8; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * q, Math.sin(a) * q) } const f = new THREE.Path(); f.absarc(0, 0, r_ * .32, 0, Math.PI * 2); s.holes.push(f); return new THREE.ExtrudeGeometry(s, { depth: .1, bevelEnabled: false }) };
    const e1 = ho(roda(.62, 10), HL, g, [-.12, .12, -.55], null, TL_), e2 = ho(roda(.42, 8), HL, g, [.62, -.55, -.55], null, TL_);
    H.mascara.anim = (t, u) => { g.rotation.y = Math.sin(u * .75) * 1.15; e1.rotation.z = t * .8; e2.rotation.z = -t * 1.18 };
  }
  { // sala: a secretaria ao terminal; o chefe sai e a porta fecha-se
    const g = novo('sala'), HP = pele('#FF9FD0', 2.4), HH = pele('#AFC0FF', 2.4); const cx = (w, h, d, x, y, z, m = HC, l = TC, pai = g) => ho(new THREE.BoxGeometry(w, h, d), m, pai, [x, y, z], null, l);
    const pessoa = (m, x, sentada) => { const p = new THREE.Group(); p.position.x = x; g.add(p); por(new THREE.SphereGeometry(.2, 24, 18), m, p, [0, sentada ? .38 : .72, 0]); por(new THREE.CapsuleGeometry(.2, .42, 6, 20), m, p, [0, sentada ? -.12 : .2, 0]);
      if (sentada) { por(new THREE.CapsuleGeometry(.09, .36, 4, 12), m, p, [-.24, -.42, 0], [0, 0, Math.PI / 2]); por(new THREE.CapsuleGeometry(.06, .34, 4, 12), m, p, [-.28, .02, .1], [0, 0, Math.PI / 2 - .2]) }
      const pes = sentada ? [] : [-1, 1].map(s => { const q = new THREE.Group(); q.position.set(s * .1, -.2, 0); p.add(q); por(new THREE.CapsuleGeometry(.075, .42, 4, 12), m, q, [0, -.3, 0]); return q }); return { p, pes } };
    linha([new THREE.Vector3(-1.9, -.92, 0), new THREE.Vector3(1.9, -.92, 0)], TC, g);
    cx(1.0, .07, .6, -1.25, -.28, 0); cx(.07, .6, .5, -1.65, -.6, 0); cx(.07, .6, .5, -.85, -.6, 0);
    cx(.46, .4, .34, -1.42, -.03, 0, HL, TL_); const luzEcra = brilho(LIMA, 1.1, .5, g, [-1.15, 0, .15]);
    cx(.42, .07, .4, -.52, -.55, 0); cx(.07, .7, .4, -.3, -.25, 0); cx(.06, .35, .06, -.52, -.75, 0);
    const ela = pessoa(HP, -.52, true); ela.p.position.y = .02; const ele = pessoa(HH, .45, false);
    const ombro = 1.62; linha([[-.42, -.92], [-.42, 1.0], [.42, 1.0], [.42, -.92]].map(([x, y]) => new THREE.Vector3(ombro + x, y, 0)), TC, g);
    const porta = new THREE.Group(); porta.position.set(ombro + .42, 0, 0); g.add(porta); const folha = cx(.84, 1.9, .05, -.42, .04, 0, HC, TC, porta); por(new THREE.SphereGeometry(.05, 12, 10), basico(LIMA), folha, [-.3, -.05, .05]);
    H.sala.anim = (t, u, v) => {                                 // v = segundos desde que lhe pedem para sair
      const a = cl((v - 1.9) / 2.2), abre = ease((v - 1.4) / .7) * (1 - ease((v - 4.3) / .6)); g.rotation.y = -.12 + Math.sin(t * .4) * .08;
      ele.p.position.x = .45 + a * 1.17; ele.p.position.z = -Math.max(0, a - .8) * 2; ele.p.visible = v < 4.2; ele.p.rotation.z = v > .3 && v < 1.6 ? Math.sin((v - .3) * 9) * .05 : 0;
      ele.pes.forEach((q, i) => q.rotation.z = a > 0 && a < 1 ? Math.sin(t * 9 + i * Math.PI) * .45 : 0); porta.rotation.y = abre * 1.25;
      ela.p.rotation.z = v > 0 && v < 3.6 ? -.1 : .06; luzEcra.material.opacity = .4 + .15 * Math.sin(t * 7) + (v > 4.3 ? .35 : 0);
    };
  }
  { // livro
    const g = novo('livro'); ho(new THREE.BoxGeometry(1.45, 1.95, .3), HB, g, [0, 0, 0], null, TC);
    por(new THREE.PlaneGeometry(1.3, 1.8), basico('#FFFFFF', { transparent: true, map: tex(390, 540, c => { c.fillStyle = 'rgba(47,91,255,.55)'; c.fillRect(0, 0, 390, 540); c.textAlign = 'center'; c.fillStyle = LIMA; c.font = '800 118px Sora'; c.fillText('1976', 195, 215); c.fillStyle = 'rgba(242,246,255,.85)'; for (let i = 0; i < 4; i++) c.fillRect(75, 290 + i * 48, i === 3 ? 150 : 240, 12) }) }), g, [0, 0, .16]);
    H.livro.anim = t => { g.rotation.y = Math.sin(t * .6) * .45; g.position.y = 3.0 + Math.sin(t * 1.1) * .05 };
  }
  { // telemovel com conversa
    const g = novo('telefone'); ho(new THREE.BoxGeometry(1.3, 2.3, .12), HB, g, [0, 0, 0], null, TC);
    const ms = [[-.12, .8, .8, 0], [.14, .45, .75, 1], [-.08, .1, .88, 0], [.2, -.25, .62, 1], [-.12, -.6, .8, 0]].map(([x, y, w, e]) => { const s = new THREE.Shape(), h = .24, q = .1; s.absarc(w / 2 - q, h / 2 - q, q, 0, Math.PI / 2); s.absarc(-w / 2 + q, h / 2 - q, q, Math.PI / 2, Math.PI); s.absarc(-w / 2 + q, -h / 2 + q, q, Math.PI, Math.PI * 1.5); s.absarc(w / 2 - q, -h / 2 + q, q, Math.PI * 1.5, Math.PI * 2); return por(new THREE.ShapeGeometry(s), basico(e ? LIMA : CIANO), g, [x, y, .09]) });
    H.telefone.anim = (t, u) => { g.rotation.y = Math.sin(t * .6) * .4; ms.forEach((m, i) => { m.scale.setScalar(Math.max(.001, ease((u - .4 - i * .6) / .35))) }) };
  }
  { // caixa de arquivo de onde sobe a listagem do codigo
    const g = novo('arquivo'); ho(new THREE.BoxGeometry(2.0, .85, 1), HB, g, [0, -.75, 0], null, TC);
    const ro = por(new THREE.PlaneGeometry(.8, .4), basico('#FFFFFF', { transparent: true, map: tex(240, 120, c => { c.fillStyle = CIANO; c.fillRect(0, 0, 240, 120); c.fillStyle = NOITE; c.font = '800 66px Sora'; c.textAlign = 'center'; c.fillText('MIT', 120, 84) }) }), g, [0, -.75, .51]);
    const fo = por(new THREE.PlaneGeometry(1.25, 1.6), basico('#FFFFFF', { transparent: true, side: THREE.DoubleSide, map: tex(375, 480, c => { c.fillStyle = 'rgba(215,255,58,.2)'; c.fillRect(0, 0, 375, 480); c.strokeStyle = LIMA; c.lineWidth = 8; c.strokeRect(4, 4, 367, 472); c.fillStyle = LIMA; c.font = '700 54px Mono'; c.fillText('ELIZA', 34, 80); const q = acaso(5); for (let i = 0; i < 10; i++) c.fillRect(34 + (i % 3) * 26, 120 + i * 33, 110 + q() * 150, 11) }) }), g, [0, -.6, 0]);
    H.arquivo.anim = (t, u) => { const k = ease((u - .5) / 1.8); fo.position.y = -.75 + k * 1.05; fo.material.opacity = k; g.rotation.y = Math.sin(t * .5) * .28 };
  }
  { // neve, para «Os invernos da IA»
    const g = novo('neve'), q = acaso(77), N = 260, base = Array.from({ length: N }, () => [(q() - .5) * 8, q() * 5, (q() - .5) * 2.6, .25 + q() * .4]);
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3));
    const pm = new THREE.PointsMaterial({ map: halo, size: .2, color: '#E8F6FF', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }); const p = new THREE.Points(geo, pm); p.frustumCulled = false; g.add(p);
    H.neve.anim = t => { const a = geo.attributes.position; base.forEach(([x, y, z, v], i) => a.setXYZ(i, x + Math.sin(t * .8 + i) * .15, 2.6 - ((y + t * v) % 5), z)); a.needsUpdate = true };
  }
  // nucleo da ELIZA: uma presenca abstrata (nunca um rosto: ELIZA nao tinha imagem)
  const nu = new THREE.Group(); sc.add(nu); const bola = por(new THREE.IcosahedronGeometry(.42, 1), HL, nu); bola.add(new THREE.LineSegments(new THREE.EdgesGeometry(bola.geometry, 1), TL_));
  const nb = brilho(LIMA, 2.2, .5, nu, [0, 0, 0]); const nc = por(new THREE.SphereGeometry(.17, 20, 14), basico('#FFFFFF'), nu);
  const NP = 128, ondas = [0, 1, 2].map(i => { const l = new THREE.LineLoop(new THREE.BufferGeometry(), [TL_, TC, TB][i]); l.geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array(NP * 3), 3)); l.frustumCulled = false; nu.add(l); return l });
  const feixe = por(new THREE.CylinderGeometry(1.5, .75, 2.7, 40, 1, true), luz(CIANO, .16), sc, [0, 1.5, -.8]); feixe.material.alphaMap = tex(8, 128, g => { const q = g.createLinearGradient(0, 0, 0, 128); q.addColorStop(0, '#000'); q.addColorStop(1, '#fff'); g.fillStyle = q; g.fillRect(0, 0, 8, 128) });
  const base = brilho(CIANO, 2.6, .5, sc, [0, .25, -.8]);

  const S = TL.segs;
  const segEm = t => { let s = S[0]; for (const g of S) if (t >= g.t0 - .3) s = g; return s };
  const vozEm = (term, t) => { for (const [q, , a, b] of term) if (q !== 'pessoa' && t >= a - .1 && t <= b + .9) return Math.min(1, (t - a + .1) * 5, (b + .9 - t) * 2); return 0 };

  // ---------- realizacao: um movimento por plano ----------
  // plano geral para a geografia; aproximacao ao holograma quando o painel muda; plano medio de quem fala
  const GERAL = [0, 3.0, 11.2, 0, 2.75, -1], HOLO = [0, 3.25, 8.3, 0, 3.0, -1], ECRA = [0, EY, 4.5, 0, EY, EZ];
  const medio = sx => [sx * 1.15, 2.95, 8.4, sx * 1.45, 2.75, -.5];
  const PERTO = sx => [sx * 1.9, 2.8, 7.6, sx * 2.5, 2.7, 0];
  const climaEm = t => { let c = 0; for (const g of S) { if (g.clima === 'confissao') c = Math.max(c, Math.min(cl((t - g.t0 + .8) / 1.2), 1 - cl((t - g.t1 - .3) / .6))) } return c };
  const vinheta = document.getElementById('clima');
  function plano(t) {
    if (V) { const g = segEm(t); if (g.plano === 'perto') return [-.55, 3.4, 15.4, -.6, 3.05, -1] }
    if (V) { const k = cl(t / TL.dur); return [Math.sin(t * .25) * .3, 3.3, 18.9 - k * 1.3, 0, 2.6, -1] }
    let i = 0; S.forEach((g, k) => { if (t >= g.t0 - .3) i = k }); const g = S[i];
    if (g.plano) return g.plano === 'perto' ? PERTO(g.lado === 'esq' ? -1 : 1) : { geral: GERAL, holo: HOLO, ecra: ECRA }[g.plano];
    if (!g.quem && i > 3) return HOLO;
    if (!g.quem) { const k = cl(t / 3.0), s = k * k * (3 - 2 * k), a = [-2.4, 5.0, 14.5, 0, 3.4, -4]; return ECRA.map((v, j) => a[j] + (v - a[j]) * s) }
    const sx = g.lado === 'esq' ? -1 : 1, d = g.t1 - g.t0, u = t - g.t0;
    if (g.novo) return u < Math.min(d * .6, 5) ? HOLO : medio(sx);
    if (g.term.some(([, , a]) => a >= g.t0 && a <= g.t1)) return HOLO;       // a escrever no ecra: ficar no ecra
    if (i === 4 || i === S.length - 1) return GERAL;
    return i % 3 === 0 ? GERAL : medio(sx);
  }

  return {
    plano,
    update(t, mini) {
      const g = segEm(t), p = g.painel, u = Math.max(0, t - g.painelT0 + .3) + (g.painelT0 < .5 ? 1 : 0), k = ease((u + .02) / .6);
      moldura(t, u);
      const cf = climaEm(t); vinheta.style.opacity = cf; hemi.intensity = 1.5 - .35 * cf; sun.intensity = 2 - .6 * cf;
      if (p) { if (p.tipo === 'terminal') terminal(p, g.term, t); else if (!mini) textos(p, u) }
      linhas(t); et.needsUpdate = true;
      ecra.scale.set(1, .06 + .94 * ease(u / .35), 1); ecra.material.opacity = .55 + .45 * ease(u / .3);
      for (const m of mats) { if (m.uniforms) { m.uniforms.t.value = t; m.uniforms.a.value = k } else m.opacity = m.userData.op * k }
      const nome = p && p.holo;
      for (const n in H) { const v = n === nome; H[n].g.visible = v; if (v) { H[n].g.position.y = (n === 'sofa' ? 2.86 : 3.08) + EY - 3.75; H[n].anim(t, u, p.sai ? u - p.sai : t - ((S.find(s => s.painelT0 === g.painelT0 && s.t0 > g.painelT0 + .1) || { t0: 1e9 }).t0)); H[n].g.scale.setScalar(n === 'neve' ? 1 : .72 + .28 * k) } }
      const temNucleo = p && (p.tipo === 'terminal' || nome === 'eliza'); nu.visible = !!temNucleo;
      if (temNucleo) {
        const f = p.tipo === 'terminal' ? vozEm(g.term, t) : .55 + .3 * Math.sin(t * 2.2);
        nu.position.set(...(nome === 'eliza' ? [0, EY - 1.2, -1.2] : [2.5, EY - .25, EZ + .55])); nu.scale.setScalar(nome === 'eliza' ? .95 * k : k);
        bola.rotation.set(t * .5, t * .7, 0); nc.scale.setScalar(.8 + f * .7 + Math.sin(t * 9) * .12 * f); nb.material.opacity = .28 + .5 * f;
        ondas.forEach((l, i) => { const a = l.geometry.attributes.position; for (let j = 0; j < NP; j++) { const q = j / NP * Math.PI * 2, rr = .58 + i * .1 + Math.sin(q * (6 + i * 3) + t * (6 + i * 2)) * (.012 + .1 * f); a.setXYZ(j, Math.cos(q) * rr, Math.sin(q) * rr, 0) } a.needsUpdate = true; l.rotation.set(Math.sin(t * .6 + i) * .35, Math.cos(t * .5 + i) * .35, 0) });
      }
      const comFeixe = !!nome && nome !== 'neve'; feixe.visible = comFeixe; feixe.material.opacity = .22 * k; base.material.opacity = comFeixe ? .75 : .35;
      terra.rotation.y = t * .006; terra.rotation.z = .3; giro.rotation.z = t * .12;
      for (const n of naves) { const x = ((t + n.des) % n.per) / n.per; n.g.position.set(-26 + x * 52, n.y + x * 1.2, n.z) }
    }
  };
}
