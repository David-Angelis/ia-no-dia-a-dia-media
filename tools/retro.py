"""Reel «jogo de plataformas retro» (pixel art original), 1080x1920, 30 fps.

Uso: python3 tools/retro.py <pasta>/cena.json [stills]  -> <pasta>/reel.mp4 (ou /tmp/retro_stills/*.jpg)

O Tiago é sugado para dentro de uma televisão antiga e acorda num jogo de plataformas em pixel art (cores da conta).
Corre da esquerda para a direita; cada burla é um inimigo que se aproxima: se ele a reconhece, salta-lhe em cima
(+pontos); se cai, o inimigo toca-lhe e perde uma vida. No fim o Tabi aparece como personagem do jogo.
Tudo original (sem personagens nem elementos de jogos existentes). Música chiptune original gerada por código.

O cena.json usa o formato do modo jogo de tools/anim3d.py (sem "esq"/"dir"):
  "header", "velocidade", "fim", "gancho", "jogo": {"vidas": 3}
  falas[]: "quem" (tiago, burlao, tabi), "texto", "nivel", "pontos", "vida", "titulo", "emoji", "chamada", "coracao", "destaque",
           "inimigo" (na fala que abre o nível): "sms" | "telefone" | "email" | "coracao" | "tecnico" | "boss"
Modelo: exemplos/retro/cena.json
"""
import json, os, shutil, subprocess, sys, wave
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim3d

FPS = 30
AQUI = os.path.dirname(os.path.abspath(__file__))
WORK = "/tmp/retro_work"


def chiptune(dur, out, sr=44100, bpm=140):
    """Música chiptune original (onda quadrada, triângulo e ruído)."""
    n = int(dur * sr); t = np.arange(n) / sr; mix = np.zeros(n)
    beat = 60 / bpm; step = beat / 4
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    f = lambda m: 440 * 2 ** ((m - 69) / 12)
    i = 0; pos = 0.0
    while pos < dur:
        ch = prog[int(pos / (beat * 4)) % 4]
        a, b = int(pos * sr), min(n, int((pos + step) * sr))
        if a >= n: break
        tt = np.arange(b - a) / sr
        nota = ch[i % 3] + 12
        env = np.exp(-tt * 18)
        mix[a:b] += 0.10 * np.sign(np.sin(2 * np.pi * f(nota) * tt)) * env
        if i % 2 == 0:  # baixo em triângulo
            fb = f(ch[0] - 12); mix[a:b] += 0.12 * (2 / np.pi) * np.arcsin(np.sin(2 * np.pi * fb * tt))
        if i % 4 == 2:  # ruído (prato)
            mix[a:b] += 0.05 * np.random.default_rng(i).standard_normal(b - a) * np.exp(-tt * 60)
        i += 1; pos += step
    st = np.stack([mix, mix], 1)
    with wave.open(out, "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())


def salto(sr=44100):
    t = np.arange(int(0.16 * sr)) / sr
    return (0.18 * np.sign(np.sin(2 * np.pi * np.cumsum(300 + 900 * t / 0.16) / sr)) * (1 - t / 0.16)).astype(np.float32)


def main(path, modo="render"):
    spec = json.load(open(path)); pasta = os.path.dirname(os.path.abspath(path))
    anim3d.preparar_node()
    tl, audios = anim3d.linha_temporal(spec)
    # niveis: inimigo, momento da resolucao (pontos ou vida)
    ev = tl["jogo"]["eventos"] if tl.get("jogo") else []
    niveis = []
    for fl, s in zip(spec["falas"], tl["segs"]):
        if fl.get("nivel"):
            t0 = s["t0"] - 0.25
            res = next((e for e in ev if e["t"] > s["t0"] and ("pontos" in e or "vida" in e)), None)
            if res:
                niveis.append({"t0": t0, "tm": res["t"], "tipo": "pontos" if "pontos" in res else "vida",
                               "inimigo": fl.get("inimigo", "telefone"), "chamada": fl.get("chamada")})
    tl["niveis"] = niveis
    tl["tstop"] = next((s["t0"] - 0.3 for s in tl["segs"] if s["quem"] == "tabi"), tl["dur"])
    web = f"{WORK}/web"; shutil.rmtree(web, ignore_errors=True); os.makedirs(web)
    shutil.copy(os.path.join(AQUI, "retro", "cena.html"), f"{web}/index.html")
    for fnt in ("Sora-800.ttf", "DejaVuSansMono-Bold.ttf"): shutil.copy(os.path.join(AQUI, "fonts", fnt), web)
    json.dump(tl, open(f"{web}/tl.json", "w"), ensure_ascii=False)
    if modo == "stills":
        ts = [0, 0.5, 1.0] + [round(e["t"] + 0.25, 2) for e in ev] + [max(0.05, (s["t0"] + s["t1"]) / 2) for s in tl["segs"]] + [tl["dur"] - 0.5]
        ts = sorted(set(ts)); out = "/tmp/retro_stills"
    else:
        ts = [i / FPS for i in range(int(tl["dur"] * FPS))]; out = f"{WORK}/fr"
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    json.dump(ts, open(f"{WORK}/tempos.json", "w"))
    srv = anim3d.servidor(web)
    try:
        subprocess.run(["node", os.path.join(anim3d.DIR3D, "render.js"), f"http://127.0.0.1:{srv.server_address[1]}/index.html", out, f"{WORK}/tempos.json"],
                       check=True, cwd=anim3d.DIR3D)
    finally:
        srv.shutdown()
    if modo == "stills":
        print("stills:", len(ts), "duracao", round(tl["dur"], 1), "->", out); return
    sr = 44100; mix = np.zeros(int(tl["dur"] * sr), np.float32)
    def junta(t0, a):
        i = int(t0 * sr); mix[i:i + len(a)] += a[: max(0, len(mix) - i)]
    for t0, a in audios: junta(t0, a)
    if spec.get("gancho"): junta(0, anim3d.som_gancho(spec["gancho"].get("som", "impacto")))
    for e in ev: junta(e["t"], anim3d.som_jogo("pontos" if e.get("pontos") else "vida" if e.get("vida") else "nivel"))
    for nv in niveis:
        if nv["tipo"] == "pontos": junta(max(0, nv["tm"] - 0.5), salto())
    with wave.open(f"{WORK}/voz.wav", "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    chiptune(tl["dur"], f"{WORK}/m.wav")
    dest = os.path.join(pasta, "reel.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{out}/%05d.jpg", "-i", f"{WORK}/voz.wav", "-i", f"{WORK}/m.wav",
                    "-filter_complex", "[2:a]volume=0.22[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", dest], check=True)
    print("ok", dest, round(tl["dur"], 1), "s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "render")
