"""Reel animado com personagens (robo Tabi + elenco), 1080x1920, 30 fps.

Uso: python3 tools/anim.py <pasta>/cena.json [stills]   -> <pasta>/reel.mp4 (ou /tmp/anim_stills/*.png)

Formato:
{
  "header": "ALERTA BURLA · IA",
  "music": 2, "velocidade": 1.15,
  "falas": [
    {"quem": "burlao", "esq": "rosa", "dir": "burlao", "titulo": "...", "texto": "...",
     "telefone": ["rosa", "burlao"], "ecra": "onda", "chamada": "CHAMADA · «NETO»"}
  ],
  "fim": {"titulo": "...", "cta": "...", "fonte": "opcional, ex.: PJ, novembro 2026"}
}
"esq"/"dir"/"titulo"/"telefone"/"ecra" passam para as falas seguintes ate mudarem.
"chamada": true ou o texto da etiqueta por cima do balao (pessoa ao telefone / mensagem).
"ecra" (Tabi): grafico, onda, telefone, check, alerta. Personagens: tabi, rosa, tiago, ana, burlao.
"texto" usa a marcacao de tools/voz.py ([[falado|legenda]], [[lento]]).
Vozes: todas vem da voz tugao, com filtro proprio por personagem (VOZES).
"""
import hashlib, json, math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music, personagens, voz

W, H, FPS = 1080, 1920, 30
B, L, D = "#2F5BFF", "#D7FF3A", "#10204F"
ESCALA = 2.4
BASE_Y = 1720
X = {"esq": 270, "dir": 800}
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
f = lambda w, s: ImageFont.truetype(os.path.join(FONTS, f"Sora-{w}.ttf"), s)
VOZES = {
    "tabi": "rubberband=pitch=1.05,aecho=0.8:0.5:7:0.25",
    "rosa": "rubberband=pitch=1.25:pitchq=quality:transients=smooth:detector=soft:window=standard,equalizer=f=3000:t=q:w=1:g=3",
    "burlao": "highpass=f=250,lowpass=f=4500",  # voz natural, efeito telefone leve
    "tiago": "rubberband=pitch=1.18:pitchq=quality:transients=smooth:detector=soft:window=standard,equalizer=f=3000:t=q:w=1:g=2",
    "ana": "rubberband=pitch=1.28:pitchq=quality:transients=smooth:detector=soft:window=standard,equalizer=f=3000:t=q:w=1:g=3",
}
# velocidade propria (>1 mais devagar); as outras usam a "velocidade" do JSON
VOZES["professor"] = "rubberband=pitch=0.92:pitchq=quality,equalizer=f=2800:t=q:w=1:g=2"  # mais grave, sem efeito de telefone
VEL = {"professor": 1.25, "rosa": 1.38, "burlao": 1.22, "tiago": 1.22, "ana": 1.3}
WORK = "/tmp/anim_work"


# ---------- sprites ----------
def sprites(necessarios):
    from playwright.sync_api import sync_playwright
    os.makedirs(f"{WORK}/spr", exist_ok=True)
    out, falta = {}, []
    for k in necessarios:
        p = f"{WORK}/spr/" + hashlib.md5(repr(k).encode()).hexdigest() + ".png"
        (out.__setitem__(k, Image.open(p).convert("RGBA")) if os.path.exists(p) else falta.append((k, p)))
    if falta:
        css = "".join(f"@font-face{{font-family:Sora;src:url(file://{FONTS}/Sora-{w}.ttf);font-weight:{w}}}" for w in (400, 600, 800))
        with sync_playwright() as pw:
            b = pw.chromium.launch(); pg = b.new_page()
            for k, p in falta:
                nome, boca, olhos, ecra, tel = k
                vw, vh = personagens.TAMANHO[nome]
                s = personagens.svg(nome, boca=boca, olhos=olhos, ecra=ecra, telefone=tel).replace("<svg ", f'<svg width="{vw*ESCALA}" height="{vh*ESCALA}" ', 1)
                pg.set_viewport_size({"width": int(vw * ESCALA), "height": int(vh * ESCALA)})
                pg.set_content(f"<html><head><style>{css}body{{margin:0;background:transparent}}</style></head><body>{s}</body></html>")
                pg.wait_for_timeout(60)
                pg.screenshot(path=p, omit_background=True)
                out[k] = Image.open(p).convert("RGBA")
            b.close()
    return out


# ---------- audio ----------
def gerar_voz(quem, texto, vel):
    os.makedirs(f"{WORK}/voz", exist_ok=True)
    h = hashlib.md5(f"{quem}|{texto}|{vel}|{VOZES[quem]}".encode()).hexdigest()
    final = f"{WORK}/voz/{h}.wav"
    if not os.path.exists(final):
        bruto = f"{WORK}/voz/{h}_b.wav"
        voz.falar(texto, bruto, velocidade=vel)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", bruto, "-af", VOZES[quem], "-ar", "44100", "-ac", "1", final], check=True)
    with wave.open(final) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return a


def envelope(a):
    n = int(len(a) / 44100 * FPS) + 1
    hop = 44100 // FPS
    rms = np.array([np.sqrt(np.mean(a[i*hop:(i+1)*hop] ** 2)) if a[i*hop:(i+1)*hop].size else 0 for i in range(n)])
    ref = np.percentile(rms[rms > 0], 90) if (rms > 0).any() else 1
    return rms / (ref + 1e-9)


# ---------- desenho ----------
def wrap(d, txt, fnt, maxw):
    linhas, cur = [], ""
    for p in txt.split():
        t = (cur + " " + p).strip()
        if d.textlength(t, font=fnt) <= maxw: cur = t
        else: linhas.append(cur); cur = p
    return linhas + [cur]


def ease(p): p = max(0, min(1, p)); return 1 - (1 - p) ** 3


def fundo():
    im = Image.new("RGB", (W, H))
    g = np.linspace(0, 1, H)[:, None]
    c1, c2 = np.array([243, 245, 255]), np.array([214, 223, 255])
    arr = (c1 * (1 - g) + c2 * g).astype(np.uint8)
    im = Image.fromarray(np.repeat(arr[:, None, :], W, 1).reshape(H, W, 3))
    d = ImageDraw.Draw(im)
    d.rectangle([0, BASE_Y - 20, W, H], fill="#C9D4FF")
    d.line([0, BASE_Y - 20, W, BASE_Y - 20], fill=D, width=6)
    return im


def desenhar_balao(im, txt, cx_alvo, estilo, aparece, rotulo=None, by1=1010):
    d = ImageDraw.Draw(im)
    fnt = f(600, 50)
    ls = wrap(d, txt, fnt, 800)
    lh = 64; pad = 40
    bw = max(d.textlength(l, font=fnt) for l in ls) + 2 * pad
    bh = len(ls) * lh + 2 * pad - 8
    by0 = by1 - bh
    bx0 = max(50, min(W - 50 - bw, cx_alvo - bw / 2))
    s = 0.85 + 0.15 * ease(aparece / 0.18)
    camada = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c = ImageDraw.Draw(camada)
    fill, txtc = {"tabi": (L, D), "chamada": (D, "#FFFFFF")}.get(estilo, ("#FFFFFF", D))
    tx = min(max(cx_alvo, bx0 + 60), bx0 + bw - 60)
    c.polygon([(tx - 30, by1 - 4), (tx + 30, by1 - 4), (tx + (cx_alvo - tx) * 0.3, by1 + 60)], fill=fill, outline=D)
    c.rounded_rectangle([bx0, by0, bx0 + bw, by1], 42, fill=fill, outline=D, width=6)
    c.line([tx - 26, by1, tx + 26, by1], fill=fill, width=8)
    c.line([tx - 30, by1, tx + (cx_alvo - tx) * 0.3, by1 + 60], fill=D, width=6)
    c.line([tx + 30, by1, tx + (cx_alvo - tx) * 0.3, by1 + 60], fill=D, width=6)
    for i, l in enumerate(ls):
        c.text((bx0 + pad, by0 + pad - 6 + i * lh), l, font=fnt, fill=txtc)
    if rotulo:
        rf = f(800, 28); rw = c.textlength(rotulo, font=rf) + 40
        c.rounded_rectangle([bx0 + 30, by0 - 26, bx0 + 30 + rw, by0 + 26], 26, fill=L, outline=D, width=4)
        c.text((bx0 + 50, by0 - 18), rotulo, font=rf, fill=D)
    if s < 1:
        cx, cy = bx0 + bw / 2, by1
        camada = camada.resize((int(W * s), int(H * s)))
        tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        tmp.paste(camada, (int(cx - cx * s), int(cy - cy * s)))
        camada = tmp
        a = camada.getchannel("A").point(lambda v: int(v * ease(aparece / 0.18)))
        camada.putalpha(a)
    im.paste(camada, (0, 0), camada)


def main(path, modo="render"):
    spec = json.load(open(path)); pasta = os.path.dirname(os.path.abspath(path))
    vel = spec.get("velocidade", 1.15)
    random.seed(3)
    # linha temporal
    falas, estado, t = [], {"esq": None, "dir": None, "titulo": "", "telefone": [], "ecra": "grafico"}, 0.35
    for fl in spec["falas"]:
        if falas and any(l in fl and fl[l] != estado[l] for l in ("esq", "dir")):
            t += 0.5  # tempo para a personagem nova entrar antes de falar
        for k in estado:
            if k in fl: estado[k] = fl[k]
        a = gerar_voz(fl["quem"], fl["texto"], VEL.get(fl["quem"], vel))
        dur = len(a) / 44100
        falas.append(dict(estado, quem=fl["quem"], texto=voz.legenda(fl["texto"]), ini=t, dur=dur, audio=a, env=envelope(a),
                          chamada=fl.get("chamada", False)))
        t += dur + 0.4
    FIM = 3.6
    total = t + FIM
    # quem ocupa cada lado, e desde quando
    lados = {"esq": [], "dir": []}
    for fl in falas:
        for lado in lados:
            if not lados[lado] or lados[lado][-1][1] != fl[lado]:
                lados[lado].append((fl["ini"] - (0.35 if fl is falas[0] else 0.6), fl[lado]))
    # sprites necessarios
    nec = set()
    for nome in {fl[l] for fl in falas for l in ("esq", "dir") if fl[l]} | {"tabi"}:
        for boca in (0, 1, 2):
            for olhos in (True, False):
                if nome == "tabi":
                    for e in ("grafico", "onda", "telefone", "check", "alerta"): nec.add((nome, boca, olhos, e, False))
                else:
                    for tel in (False, True): nec.add((nome, boca, olhos, "", tel))
    spr = sprites(nec)
    base = fundo()
    piscar = {n: sorted(random.uniform(0, total) for _ in range(int(total / 3) + 2)) for n in personagens.TAMANHO}

    def fala_em(tt):
        cur = None
        for fl in falas:
            if tt >= fl["ini"] - 0.35: cur = fl
        return cur

    def sprite(nome, tt, fl):
        a_falar = fl and fl["quem"] == nome and fl["ini"] <= tt < fl["ini"] + fl["dur"]
        boca = 0
        if a_falar:
            i = int((tt - fl["ini"]) * FPS); v = fl["env"][min(i, len(fl["env"]) - 1)]
            boca = 2 if v > 0.6 else 1 if v > 0.22 else 0
        olhos = not any(0 <= tt - p < 0.13 for p in piscar[nome])
        if nome == "tabi": return spr[(nome, boca, olhos, (fl or {}).get("ecra", "grafico"), False)], a_falar
        tel = bool(fl) and nome in (fl.get("telefone") or [])
        return spr[(nome, boca, olhos, "", tel)], a_falar

    def quadro(n):
        tt = n / FPS
        im = base.copy(); d = ImageDraw.Draw(im)
        if tt >= total - FIM:
            return final(tt - (total - FIM))
        fl = fala_em(tt)
        # cabecalho
        hf = f(800, 30); hw = d.textlength(spec["header"], font=hf) + 56
        d.rounded_rectangle([(W - hw) / 2, 90, (W + hw) / 2, 150], 30, fill=D)
        d.text(((W - hw) / 2 + 28, 102), spec["header"], font=hf, fill=L)
        if fl and fl["titulo"]:
            tf = f(800, 66)
            for i, l in enumerate(wrap(d, fl["titulo"], tf, 960)):
                d.text(((W - d.textlength(l, font=tf)) / 2, 200 + i * 82), l, font=tf, fill=D)
        # personagens
        for lado, hist in lados.items():
            idx = max([i for i, (t0, _) in enumerate(hist) if t0 <= tt] or [0])
            t0, nome = hist[idx]
            ant = hist[idx - 1][1] if idx > 0 else None
            p = (tt - t0) / 0.5
            sinal = -1 if lado == "esq" else 1
            desenhos = []
            if p < 1 and ant: desenhos.append((ant, X[lado] + sinal * 700 * ease(p / 0.7)))
            if nome:
                entra = 1 if (idx == 0 and t0 <= 0) else ease(p)
                desenhos.append((nome, X[lado] + sinal * 700 * (1 - entra)))
            for nm, cx in desenhos:
                s, fala_agora = sprite(nm, tt, fl)
                fase = 0 if lado == "esq" else 1.7
                bob = math.sin(tt * 2 * math.pi * 0.7 + fase) * 6 + (abs(math.sin(tt * 2 * math.pi * 2.2)) * -10 if fala_agora else 0)
                if nm == "rosa" and fl and fl.get("chamada") and fl["quem"] == "burlao" and tt - fl["ini"] < 0.6:
                    cx += math.sin(tt * 60) * 6  # o telefone a tocar: treme
                sh = Image.new("RGBA", (300, 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([0, 0, 300, 40], fill=(16, 32, 79, 50))
                im.paste(sh, (int(cx - 150), BASE_Y - 34), sh)
                im.paste(s, (int(cx - s.width / 2), int(BASE_Y - s.height + bob)), s)
        # balao
        if fl and tt >= fl["ini"] - 0.15:
            lado = "esq" if fl["esq"] == fl["quem"] else "dir"
            estilo = "tabi" if fl["quem"] == "tabi" else "chamada" if fl["chamada"] else "pessoa"
            alt = personagens.TAMANHO[fl["quem"]][1] * ESCALA
            desenhar_balao(im, fl["texto"], X[lado], estilo, tt - (fl["ini"] - 0.15), (fl["chamada"] if isinstance(fl["chamada"], str) else "CHAMADA") if fl["chamada"] else None,
                           by1=int(BASE_Y - alt - 10))
        return im

    def final(tt):
        im = Image.new("RGB", (W, H), D); d = ImageDraw.Draw(im)
        s, _ = sprite("tabi", total, None)
        s = s.rotate(math.sin(tt * 5) * 5, resample=Image.BICUBIC, center=(s.width * 0.83, s.height * 0.4))
        k = ease(tt / 0.4)
        d.ellipse([W / 2 - 430, 1060 + (1 - k) * 300, W / 2 + 430, 1060 + 860 + (1 - k) * 300], fill="#F3F5FF")
        im.paste(s, (int((W - s.width) / 2), int(1080 + (1 - k) * 300 + math.sin(tt * 4) * 8)), s)
        tf = f(800, 76)
        for i, l in enumerate(wrap(d, spec["fim"]["titulo"], tf, 940)):
            d.text(((W - d.textlength(l, font=tf)) / 2, 330 + i * 96), l, font=tf, fill=L)
        cf = f(600, 42); cw = d.textlength(spec["fim"]["cta"], font=cf) + 80
        d.rounded_rectangle([(W - cw) / 2, 820, (W + cw) / 2, 910], 45, fill=L)
        d.text(((W - cw) / 2 + 40, 840), spec["fim"]["cta"], font=cf, fill=D)
        if spec["fim"].get("fonte"):
            ff = f(400, 30)
            for i, l in enumerate(wrap(d, "Fonte: " + spec["fim"]["fonte"], ff, 900)):
                d.text(((W - d.textlength(l, font=ff)) / 2, 950 + i * 42), l, font=ff, fill="#FFFFFF")
        return im

    nq = int(total * FPS)
    if modo == "stills":
        os.makedirs("/tmp/anim_stills", exist_ok=True)
        marcas = [fl["ini"] + min(0.8, fl["dur"] / 2) for fl in falas] + [total - 1]
        for i, tt in enumerate(marcas):
            quadro(int(tt * FPS)).save(f"/tmp/anim_stills/{i:02d}.png")
        print("stills:", len(marcas), "duracao", round(total, 1)); return
    # video
    tmp = f"{WORK}/v.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for n in range(nq):
        p.stdin.write(quadro(n).tobytes())
    p.stdin.close(); p.wait()
    # audio
    pista = np.zeros(int(total * 44100) + 44100, np.float32)
    for fl in falas:
        i = int(fl["ini"] * 44100); pista[i:i + len(fl["audio"])] += fl["audio"]
    with wave.open(f"{WORK}/voz.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100)
        w.writeframes((np.clip(pista, -1, 1) * 32767).astype(np.int16).tobytes())
    music.make(total, f"{WORK}/m.wav", spec.get("music", 0))
    saida = os.path.join(pasta, "reel.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", f"{WORK}/voz.wav", "-i", f"{WORK}/m.wav",
                    "-filter_complex", "[2:a]volume=0.12[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", saida + ".tmp.mp4"], check=True)
    os.replace(saida + ".tmp.mp4", saida)
    print("ok", saida, round(total, 1), "s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "render")
