"""Marca animada do canal: intro dos videos longos, logotipo de canto e assinatura dos Reels e Shorts.

Uso:
  python3 tools/intro.py gerar <pasta>
      intro-historia.mp4 e intro-prova.mp4 (16:9, 2,6 s), canto.png (1080x1920, transparente),
      assinatura.mov (9:16, 1 s, transparente) e assinatura.wav
  python3 tools/intro.py longo <video.mp4> <intro.mp4> <segundo_do_corte> <saida.mp4> [inicio fim]
      poe a intro depois do gancho, no instante indicado
  python3 tools/intro.py curto <video.mp4> <pasta> <saida.mp4> [inicio]
      poe o logotipo no canto e a assinatura no fim (sobre a ultima imagem)
Nunca escreve por cima do video de origem. O desenho e o ritmo estao em tools/anim3d/intro.html.
Som: sempre as mesmas tres notas (sol, re, si), geradas por codigo; a assinatura usa as duas ultimas.
"""
import functools, http.server, json, os, shutil, subprocess, sys, tempfile, threading, wave
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__)); DIR3D = os.path.join(AQUI, "anim3d")
FPS, SR, DUR_INTRO, DUR_ASSIN = 30, 48000, 2.6, 1.0
X264 = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-movflags", "+faststart"]

CAPTURA = """
const { chromium } = require('playwright'); const fs = require('fs');
const [url, out, tempos, w, h, alfa] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: +w, height: +h } });
  p.on('pageerror', e => { console.log('ERRO', e.message); process.exit(1) });
  await p.goto(url); await p.waitForFunction('window.READY', null, { timeout: 60000 });
  for (const [i, t] of JSON.parse(tempos)) {
    await p.evaluate(t => setT(t), t);
    const nome = `${out}/${String(i).padStart(4, '0')}`;
    await p.screenshot(alfa === '1' ? { path: nome + '.png', omitBackground: true } : { path: nome + '.jpg', type: 'jpeg', quality: 96 });
  }
  await b.close();
})();
"""


def ff(*a): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)


class Silencioso(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def servidor(pasta):
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Silencioso, directory=pasta))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def quadros(consulta, instantes, out, w, h, alfa=False, processos=4):
    """Uma imagem por instante, em varios processos (cada quadro so depende do seu instante)."""
    web = tempfile.mkdtemp(); os.makedirs(out, exist_ok=True)
    tres = os.path.join(DIR3D, "node_modules", "three")
    if not os.path.exists(tres): subprocess.run(["npm", "install", "--silent"], cwd=DIR3D, check=True)
    for f in (os.path.join(DIR3D, "intro.html"), os.path.join(tres, "build", "three.module.js"),
              os.path.join(tres, "examples", "jsm", "geometries", "RoundedBoxGeometry.js"), os.path.join(AQUI, "fonts", "Sora-800.ttf")):
        shutil.copy(f, web)
    srv = servidor(web); url = f"http://127.0.0.1:{srv.server_address[1]}/intro.html?{consulta}"
    lista = list(enumerate(instantes))
    try:
        ps = [subprocess.Popen(["node", "-", url, out, json.dumps(lista[j::processos]), str(w), str(h), "1" if alfa else "0"], stdin=subprocess.PIPE, cwd=DIR3D)
              for j in range(min(processos, len(lista)))]
        for p in ps: p.stdin.write(CAPTURA.encode()); p.stdin.close()
        if any([p.wait() for p in ps]): sys.exit("falhou o render")
    finally:
        srv.shutdown(); shutil.rmtree(web)


def som(caminho, dur, notas, sopros, graves):
    """notas: (instante, frequencias, volume); sopros: (inicio, fim, volume); graves: (instante, volume)."""
    n = int(dur * SR); seco = np.zeros(n + SR)
    for t0, freqs, vol in notas:
        t = np.arange(SR) / SR
        for f in freqs:                              # piano eletrico FM: ataque claro, corpo quente
            s = np.sin(2 * np.pi * f * t + 1.6 * np.exp(-t * 9) * np.sin(2 * np.pi * f * t) + .5 * np.exp(-t * 28) * np.sin(14 * np.pi * f * t))
            i = int(t0 * SR); s = s * np.minimum(1, t / .003) * np.exp(-t * 3.4) * vol / len(freqs) ** .5; seco[i:i + SR] += s[:len(seco) - i]
    rng = np.random.default_rng(3)
    for a, b, vol in sopros:
        m = int((b - a) * SR); x = np.arange(m) / m; ru = rng.standard_normal(m); y = np.zeros(m); e1 = e2 = 0.0
        cor = 1 - np.exp(-2 * np.pi * (300 + 3200 * x ** 2) / SR)
        for k in range(m): e1 += cor[k] * (ru[k] - e1); e2 += .03 * (e1 - e2); y[k] = e1 - e2
        i = int(a * SR); seco[i:i + m] += y * np.sin(np.pi * x ** 1.8) ** 2 * vol
    for t0, vol in graves:
        t = np.arange(int(.5 * SR)) / SR; i = int(t0 * SR)
        s = np.sin(2 * np.pi * np.cumsum(52 + 70 * np.exp(-t * 30)) / SR) * np.exp(-t * 9) * vol; seco[i:i + len(s)] += s[:len(seco) - i]
    ir = rng.standard_normal((int(.5 * SR), 2)) * np.exp(-np.arange(int(.5 * SR)) / SR * 11)[:, None]; ir /= np.sqrt((ir ** 2).sum(0))
    tam = len(seco) + len(ir)
    est = np.stack([seco[:n] + .16 * np.fft.irfft(np.fft.rfft(seco, tam) * np.fft.rfft(ir[:, c], tam), tam)[:n] for c in (0, 1)], 1)
    fim = int(.12 * SR); est[-fim:] *= np.linspace(1, 0, fim)[:, None]; est *= .75 / np.abs(est).max()
    with wave.open(caminho, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((est * 32767).astype("<i2").tobytes())


SOL, RE, SI = 392.0, 587.33, 987.77


def gerar(pasta):
    os.makedirs(pasta, exist_ok=True); tmp = tempfile.mkdtemp()
    som(f"{tmp}/intro.wav", DUR_INTRO, [(.10, [SOL], .5), (.55, [RE], .55), (1.0, [SOL / 2, SOL, SI], .9)], [(.36, .98, .35), (2.2, 2.58, .3)], [(1.0, .8)])
    som(f"{pasta}/assinatura.wav", DUR_ASSIN, [(.06, [RE], .55), (.28, [SOL / 2, SOL, SI], .9)], [(0, .3, .25)], [(.28, .7)])
    for serie in ("historia", "prova"):
        quadros(f"modo=intro&serie={serie}", [i / FPS for i in range(round(DUR_INTRO * FPS))], f"{tmp}/{serie}", 1920, 1080)
        ff("-framerate", str(FPS), "-i", f"{tmp}/{serie}/%04d.jpg", "-i", f"{tmp}/intro.wav", *X264, f"{pasta}/intro-{serie}.mp4")
    quadros("modo=canto", [0], f"{tmp}/canto", 1080, 1920, True); shutil.copy(f"{tmp}/canto/0000.png", f"{pasta}/canto.png")
    quadros("modo=assinatura", [i / FPS for i in range(round(DUR_ASSIN * FPS))], f"{tmp}/assin", 1080, 1920, True)
    ff("-framerate", str(FPS), "-i", f"{tmp}/assin/%04d.png", "-c:v", "qtrle", f"{pasta}/assinatura.mov")
    shutil.rmtree(tmp)


def duracao(v): return float(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of", "csv=p=0", v]))


def longo(video, intro, corte, saida, ini=0.0, fim=None):
    assert os.path.abspath(video) != os.path.abspath(saida)
    fim = fim or duracao(video); fa = f"aformat=sample_rates={SR}:channel_layouts=stereo"
    ff("-ss", str(ini), "-t", str(corte - ini), "-i", video, "-i", intro, "-ss", str(corte), "-t", str(fim - corte), "-i", video, "-filter_complex",
       f"[0:a]{fa},afade=t=out:st={corte - ini - 0.08}:d=0.08[a0];[1:a]{fa}[a1];[2:a]{fa},afade=t=in:d=0.08[a2];"
       "[0:v]setsar=1[v0];[1:v]setsar=1[v1];[2:v]setsar=1[v2];[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", "-r", str(FPS), *X264, saida)


def curto(video, pasta, saida, ini=0.0):
    assert os.path.abspath(video) != os.path.abspath(saida)
    d = round((duracao(video) - ini) * FPS) / FPS
    ff("-ss", str(ini), "-i", video, "-loop", "1", "-t", str(d), "-framerate", str(FPS), "-i", f"{pasta}/canto.png", "-i", f"{pasta}/assinatura.mov", "-i", f"{pasta}/assinatura.wav", "-filter_complex",
       f"[0:v]setsar=1,fps={FPS},tpad=stop_mode=clone:stop_duration={DUR_ASSIN}[b];[b][1:v]overlay=eof_action=pass[c];[2:v]setpts=PTS+{d}/TB[s];[c][s]overlay=eof_action=repeat[v];"
       f"[0:a]aformat=sample_rates={SR}:channel_layouts=stereo,atrim=0:{d},apad=whole_dur={d + DUR_ASSIN}[a0];[3:a]adelay={round(d * 1000)}:all=1[a1];[a0][a1]amix=2:duration=first:normalize=0[a]",
       "-map", "[v]", "-map", "[a]", "-t", str(d + DUR_ASSIN), *X264, saida)


if __name__ == "__main__":
    cmd, a = sys.argv[1], sys.argv[2:]
    if cmd == "gerar": gerar(a[0])
    elif cmd == "longo": longo(a[0], a[1], float(a[2]), a[3], *map(float, a[4:6]))
    elif cmd == "curto": curto(a[0], a[1], a[2], *map(float, a[3:4]))
    else: sys.exit(__doc__)
