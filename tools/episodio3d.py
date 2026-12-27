"""Episodio YouTube «História da IA» em 3D, estilo desenho animado (16:9, 1920x1080, 30 fps).

Le o MESMO episodio.json que tools/episodio_anim.py (formato conversa: Tabi conta a historia ao Tiago).
O painel ilustrado (terminal, titulo, ano, pessoas...) e desenhado por episodio_anim.py e aparece num ecra grande
na parede de um estudio 3D; as personagens sao bonecos 3D arredondados com contorno escuro e sombreado em 3 tons
(tools/anim3d/episodio.html): boca sincronizada com a voz, piscar de olhos, squash & stretch ao falar, gestos
(«aponta» para o ecra quando o painel muda, «pergunta» nas falas com «?», «espanto» com «!»), cabecas que se viram
para quem fala ou para o ecra, camara que se aproxima de quem fala e entra no ecra nas cenas sem voz.

Uso: python3 tools/episodio3d.py youtube/epNN-tema/episodio.json [stills]
Escreve episodio.mp4, legendas.srt, miniatura.png (3D) e a descricao com «Capítulos:» no JSON.
"cenario": "futuro" no JSON troca o estudio por uma estacao orbital com hologramas 3D (tools/anim3d/futuro.js; campos "holo" e "chave" nos paineis).
"ritmo" (por fala): multiplica a velocidade da voz (1.2 = mais devagar).
"neve" (0 a 1; por fala, no cenario «futuro», fica ate ser trocado): neva dentro da estacao, com gelo no chao e a personagem a tremer acima de 0.6.
"miniatura": true num painel escolhe-o para a imagem da miniatura (por omissao, o primeiro painel de titulo).
Por fala, no cenario «futuro»: "plano" (perto, geral, holo, ecra), "clima": "confissao" (luz baixa); em qualquer cenario: "pausa" (s de silencio depois), "gesto".
Paineis da serie «IA à prova» (mensagens, placar, folha, duelo...): ver tools/paineis_prova.py. Por fala: "passo": N mostra os N primeiros
elementos do painel e "quando": fracao da fala em que isso acontece (0.1 por omissao). No estudio normal: "plano" (ecra, perto, geral),
"clima": "tenso" (luz baixa) e "mochila": true (Tiago). "cenario": "prova" muda as cores do estudio.
"vertical": true (so com o cenario «futuro») gera em 9:16, para teasers; sem miniatura.
maquete: video leve para mostrar antes do render (1280x720, 15 fps, em /tmp/ep3d_maquete.mp4; nada muda na pasta do episodio alem do texto).
stills: uma imagem por fala em /tmp/ep3d_stills/ (+ miniatura), para rever antes do render (~25 min por episodio de 3,5 min).
Requer Node + Playwright (Chromium) e three.js (`cd tools/anim3d && npm install`, automatico).
"""
import hashlib, json, os, re, shutil, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim as A, episodio_anim as EA, music, paineis_prova as PP, voz, youtube
from anim3d import preparar_node, servidor, DIR3D

FPS, PFPS = 30, 15
AQUI = os.path.dirname(os.path.abspath(__file__))
WORK = "/tmp/ep3d_work"
PROCESSOS = 4 if (os.cpu_count() or 2) >= 4 else 2


def gesto(quem, texto, painel_novo):
    if quem == "tabi": return "aponta" if painel_novo else "explica"
    t = texto.strip()
    if t.endswith("?"): return "pergunta"
    if t.endswith("!"): return "espanto"
    return "fala"


def linha_temporal(spec):
    vel = spec.get("velocidade", 1.12)
    estado = {"esq": None, "dir": None, "ecra": "grafico", "painel": None, "neve": 0}
    falas, t, term, caps, trocas, passos = [], 0.3, [], [], [], []
    for fl in spec["falas"]:
        if falas and any(l in fl and fl[l] != estado[l] for l in ("esq", "dir")): t += 0.6
        for k in estado:
            if k in fl: estado[k] = fl[k]
        if fl.get("quem"):
            a = A.gerar_voz(fl["quem"], fl["texto"], A.VEL.get(fl["quem"], vel) * fl.get("ritmo", 1)); dur = len(a) / 44100
        else:
            a = np.zeros(1, np.float32); dur = fl.get("dur", 3.0)
        novo = "painel" in fl
        if novo: term = []; passos = []; trocas.append(t)
        if "passo" in fl: passos.append((t + dur * fl.get("quando", 0.1), fl["passo"]))
        novas = fl.get("terminal", [])
        for k, (quem, txt) in enumerate(novas):
            ini = t + k * dur / max(1, len(novas)) + 0.1; fim = ini + min(len(txt) / 20, dur / max(1, len(novas)) - 0.2)
            term.append((quem, txt, ini, max(ini + 0.2, fim)))
        if fl.get("capitulo"): caps.append((t, fl["capitulo"]))
        texto = voz.legenda(fl.get("texto", ""))
        falas.append(dict(estado, quem=fl.get("quem"), texto=texto, ini=t, dur=dur, audio=a, term=list(term),
                          rotulo=fl.get("rotulo"), novo=novo, gesto=fl.get("gesto") or (gesto(fl["quem"], texto, novo) if fl.get("quem") else None)))
        falas[-1].update(passos=list(passos), mochila=fl.get("mochila"), clima=fl.get("clima"), plano=fl.get("plano"))
        t += dur + fl.get("pausa", 0.35 if fl.get("quem") else 0.1)
    return falas, t + 1.2, caps, trocas


def main(path, modo="render"):
    spec = json.load(open(path)); pasta = os.path.dirname(os.path.abspath(path))
    preparar_node()
    falas, total, caps, trocas = linha_temporal(spec)
    web = f"{WORK}/web"; shutil.rmtree(WORK, ignore_errors=True); os.makedirs(f"{web}/p")
    for src, dst in [(os.path.join(DIR3D, "episodio.html"), "index.html"),
                     (os.path.join(DIR3D, "node_modules", "three", "build", "three.module.js"), "three.module.js"),
                     (os.path.join(DIR3D, "node_modules", "three", "examples", "jsm", "geometries", "RoundedBoxGeometry.js"), "RoundedBoxGeometry.js"),
                     (os.path.join(AQUI, "fonts", "Sora-800.ttf"), "Sora-800.ttf"), (os.path.join(AQUI, "fonts", "Sora-600.ttf"), "Sora-600.ttf")]:
        shutil.copy(src, f"{web}/{dst}")
    futuro = spec.get("cenario") == "futuro"; vertical = bool(spec.get("vertical"))
    lw, lh = ("1080", "1920") if vertical else ("1920", "1080")
    if futuro:
        shutil.copy(os.path.join(DIR3D, "futuro.js"), web)
        for n in ("DejaVuSansMono", "DejaVuSansMono-Bold"): shutil.copy(os.path.join(AQUI, "fonts", n + ".ttf"), web)

    # painel: desenhado por episodio_anim a 15 imagens/s, imagens repetidas guardadas uma vez
    def fala_em(tt):
        cur = falas[0]
        for fl in falas:
            if tt >= fl["ini"] - 0.3: cur = fl
        return cur
    caixa = (EA.PX0 - 4, EA.PY0 - 4, EA.PX1 + 4, EA.PY1 + 4)
    ids, pan = {}, []
    for k in range(int(total * PFPS) + 1):
        tt = k / PFPS; fl = fala_em(tt)
        if futuro or not fl["painel"]: pan.append(-1); continue
        ini_p = next(f_["ini"] for f_ in falas if f_["painel"] is fl["painel"])
        im = Image.new("RGBA", (EA.W, EA.H), (0, 0, 0, 0))
        if fl["painel"]["tipo"] in PP.TIPOS: PP.desenhar(im, fl["painel"], tt, fl["passos"], pasta)
        else: EA.painel(im, fl["painel"], max(0.0, tt - ini_p), tt, fl["term"])
        im = im.crop(caixa); h = hashlib.md5(im.tobytes()).hexdigest()
        if h not in ids:
            ids[h] = len(ids); im.save(f"{web}/p/{ids[h]}.png", compress_level=1)
        pan.append(ids[h])

    segs = []
    for fl in falas:
        lado = None
        if fl["quem"]: lado = "esq" if fl["esq"] == fl["quem"] else "dir"
        segs.append({"quem": fl["quem"], "t0": fl["ini"], "t1": fl["ini"] + fl["dur"], "texto": fl["texto"], "lado": lado,
                     "env": A.envelope(fl["audio"]).tolist() if fl["quem"] else [], "ecra": fl["ecra"], "gesto": fl["gesto"],
                     "rotulo": fl["rotulo"], "esq": fl["esq"], "dir": fl["dir"], "plano": fl["plano"], "clima": fl["clima"], "mochila": fl["mochila"]})
        if futuro:
            t0p = next(f_["ini"] for f_ in falas if f_["painel"] is fl["painel"])
            segs[-1].update(painel=fl["painel"], painelT0=t0p, term=fl["term"], novo=fl["novo"], clima=fl["clima"], plano=fl["plano"], neve=fl["neve"])
    pres = []
    for lado in ("esq", "dir"):
        cur = None
        for i, s in enumerate(segs):
            if s[lado] != (cur and cur["nome"]):
                if cur: cur["t1"] = s["t0"] - 0.6
                cur = {"nome": s[lado], "lado": lado, "t0": 0 if i == 0 else s["t0"]} if s[lado] else None
                if cur: pres.append(cur)
        if cur: cur["t1"] = total + 5
    tl = {"dur": total, "header": spec["header"], "segs": segs, "presencas": pres, "elenco": sorted({p["nome"] for p in pres}),
          "pan": pan, "pfps": PFPS, "trocas": trocas[1:], "cenario": spec.get("cenario"), "vertical": vertical}
    json.dump(tl, open(f"{web}/tl.json", "w"), ensure_ascii=False)
    print(f"painel: {len(ids)} imagens unicas; duracao {total:.1f} s")

    # legendas e descricao
    with open(os.path.join(pasta, "legendas.srt"), "w") as fs:
        k = 1
        for fl in falas:
            if fl["quem"]:
                fs.write(f"{k}\n{youtube.srt_time(fl['ini'])} --> {youtube.srt_time(fl['ini'] + fl['dur'])}\n{fl['texto']}\n\n"); k += 1
    linhas = [f"{int(c//60):02d}:{int(c%60):02d} {n}" for c, n in [(0.0 if i == 0 else c, n) for i, (c, n) in enumerate(caps)]]
    spec["description"] = spec.get("intro", "") + "\n\nCapítulos:\n" + "\n".join(linhas) + "\n\n" + spec.get("fim", "")
    json.dump(spec, open(path, "w"), ensure_ascii=False, indent=1)

    # instante para a miniatura: a fala mais longa do Tabi
    # miniatura: quadro sem interface, com o painel do titulo do episodio no ecra
    t_min = next((fl["ini"] + 1.0 for fl in falas if fl["painel"] and fl["painel"].get("tipo") in ("titulo", "ano") and fl["novo"]), 2.0)
    t_min = next((fl["ini"] + fl["dur"] * 0.6 for fl in falas if fl["painel"] and fl["painel"].get("miniatura")), t_min)
    srv = servidor(web); url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    try:
        if modo == "stills":
            out = "/tmp/ep3d_stills"; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
            ts = [max(0.05, s["t0"] + (s["t1"] - s["t0"]) * 0.7) for s in segs]
            json.dump(ts, open(f"{WORK}/t.json", "w"))
            subprocess.run(["node", os.path.join(DIR3D, "render.js"), url, out, f"{WORK}/t.json", lw, lh], check=True, cwd=DIR3D)
            if not vertical: fazer_miniatura(spec, url, t_min, os.path.join(pasta, "miniatura.png"))
            print("stills", len(ts), "->", out, "| duracao", round(total, 1)); print("\n".join(linhas)); return
        out = f"{WORK}/fr"; os.makedirs(out)
        maquete = modo == "maquete"; fps = 15 if maquete else FPS; amb = dict(os.environ, ESCALA="0.6667" if maquete else "1")
        ts = [i / fps for i in range(int(total * fps))]
        n = len(ts); partes = [(i * n // PROCESSOS, (i + 1) * n // PROCESSOS) for i in range(PROCESSOS)]
        procs = []
        for j, (a, b) in enumerate(partes):
            json.dump(ts[a:b], open(f"{WORK}/t{j}.json", "w"))
            procs.append(subprocess.Popen(["node", os.path.join(DIR3D, "render.js"), url, out, f"{WORK}/t{j}.json", lw, lh, str(a)], cwd=DIR3D, env=amb))
        if any(p.wait() for p in procs): sys.exit("falhou o render 3D")
        if not vertical and not maquete: fazer_miniatura(spec, url, t_min, os.path.join(pasta, "miniatura.png"))
    finally:
        srv.shutdown()

    # audio: vozes + teclado do terminal + musica
    pista = np.zeros(int(total * 44100) + 44100, np.float32)
    for fl in falas:
        if fl["quem"]: i = int(fl["ini"] * 44100); pista[i:i + len(fl["audio"])] += fl["audio"]
    clique = (np.random.default_rng(1).standard_normal(260) * np.exp(-np.arange(260) / 40)).astype(np.float32) * 0.12
    vistos = set()
    for fl in falas:
        for quem, txt, ini, fim in fl["term"]:
            if (txt, ini) in vistos: continue
            vistos.add((txt, ini))
            for c in range(len(txt)):
                if txt[c] == " ": continue
                i = int((ini + (fim - ini) * c / max(1, len(txt))) * 44100); pista[i:i + 260] += clique
    tp = np.arange(int(0.45 * 44100)) / 44100       # paineis «IA à prova»: um toque curto por elemento, uma pancada por carimbo
    toque_p = (np.sin(2 * np.pi * 740 * tp) * np.exp(-tp * 26) * 0.10).astype(np.float32)
    pancada = ((np.sin(2 * np.pi * (95 - 60 * tp) * tp) * np.exp(-tp * 11) + np.random.default_rng(2).standard_normal(len(tp)) * np.exp(-tp * 60) * 0.35) * 0.45).astype(np.float32)
    for t0, tipo in sorted({(t0, "pancada" if fl["painel"]["tipo"] == "veredicto" or n > len(fl["painel"].get("lista", [0] * 99)) else "toque")
                            for fl in falas if fl["painel"] for t0, n in fl["passos"]}):
        i = int(t0 * 44100); s_ = pancada if tipo == "pancada" else toque_p; pista[i:i + len(s_)] += s_[:max(0, len(pista) - i)]
    if futuro:                                      # estacao orbital: zumbido baixo e um toque ascendente em cada holograma novo
        tz = np.arange(len(pista)) / 44100
        pista += (0.006 * np.sin(2 * np.pi * 55 * tz) + 0.004 * np.sin(2 * np.pi * 82.5 * tz) * (1 + 0.5 * np.sin(2 * np.pi * 0.13 * tz))).astype(np.float32)
        tb = np.arange(int(0.5 * 44100)) / 44100; fr = 320 + 900 * (tb / 0.5) ** 1.6
        toque = (np.sin(2 * np.pi * np.cumsum(fr) / 44100) * np.sin(np.pi * tb / 0.5) ** 2 * 0.07).astype(np.float32)
        for tr in trocas[1:]: i = int((tr - 0.35) * 44100); pista[i:i + len(toque)] += toque
    with wave.open(f"{WORK}/voz.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100)
        w.writeframes((np.clip(pista, -1, 1) * 32767).astype(np.int16).tobytes())
    music.make(total, f"{WORK}/m.wav", spec.get("music", 0))
    saida = "/tmp/ep3d_maquete.mp4" if maquete else os.path.join(pasta, "episodio.mp4")   # «futuro»: debito limitado, o GitHub recusa ficheiros acima de 100 MB
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{out}/%05d.jpg", "-i", f"{WORK}/voz.wav", "-i", f"{WORK}/m.wav",
                    "-filter_complex", "[2:a]volume=0.08[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", *(["-vf", "scale=1280:720"] if maquete else []), "-c:v", "libx264", *(["-preset", "medium", "-crf", "22", "-maxrate", "3000k", "-bufsize", "9000k"] if futuro else ["-preset", "veryfast", "-crf", "19"]), "-tune", "animation", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total:.2f}", saida + ".tmp.mp4"], check=True)
    os.replace(saida + ".tmp.mp4", saida)
    print(f"{saida} ({total:.0f}s)"); print("\n".join(linhas))


def fazer_miniatura(spec, url, t, out):
    d = f"{WORK}/mini"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    json.dump([t], open(f"{WORK}/tm.json", "w"))
    subprocess.run(["node", os.path.join(DIR3D, "render.js"), url + "?mini=1", d, f"{WORK}/tm.json", "1920", "1080"], check=True, cwd=DIR3D)
    miniatura(spec, f"{d}/00000.jpg", out)


def miniatura(spec, quadro, out):
    """Miniatura 1280x720: imagem 3D do episodio, com titulo a esquerda e o ano em destaque."""
    m = spec["miniatura"]; F = lambda w, s: ImageFont.truetype(os.path.join(AQUI, "fonts", f"Sora-{w}.ttf"), s)
    im = Image.open(quadro).convert("RGB").resize((1280, 720), Image.LANCZOS)
    vel = Image.new("RGBA", (1280, 720), (0, 0, 0, 0)); g = np.zeros((720, 1280, 4), np.uint8)
    g[..., :3] = (16, 32, 79); g[..., 3] = np.clip((1 - np.linspace(0, 1, 1280) / 0.62) * 235, 0, 235).astype(np.uint8)[None, :]
    vel = Image.fromarray(g, "RGBA"); im.paste(vel, (0, 0), vel); d = ImageDraw.Draw(im)
    serie = spec["serie"].upper(); sw = d.textlength(serie, font=F(800, 30))
    d.rounded_rectangle((60, 50, 60 + sw + 50, 104), 27, fill=(215, 255, 58)); d.text((85, 77), serie, font=F(800, 30), fill=(16, 32, 79), anchor="lm")
    y = 150
    for ln in EA.wrap(d, m["linha1"], F(800, 92), 700):
        d.text((60, y), ln, font=F(800, 92), fill=(255, 255, 255), stroke_width=6, stroke_fill=(16, 32, 79)); y += 104
    for ln in EA.wrap(d, m.get("linha2", ""), F(800, 60), 700):
        d.text((60, y + 6), ln, font=F(800, 60), fill=(215, 255, 58), stroke_width=5, stroke_fill=(16, 32, 79)); y += 72
    if m.get("destaque"):
        mau = m.get("cor") == "alerta"
        d.rounded_rectangle((60, 560, 60 + 60 + d.textlength(m["destaque"], font=F(800, 80)), 670), 30, fill=(226, 58, 70) if mau else (215, 255, 58), outline=(16, 32, 79), width=6)
        d.text((90, 615), m["destaque"], font=F(800, 80), fill=(255, 255, 255) if mau else (16, 32, 79), anchor="lm")
    d.text((1220, 690), f"Ep. {spec['numero']}", font=F(800, 34), fill=(255, 255, 255), anchor="rm", stroke_width=4, stroke_fill=(16, 32, 79))
    im.save(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "render")
