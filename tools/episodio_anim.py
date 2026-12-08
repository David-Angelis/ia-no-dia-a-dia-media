"""Episodio YouTube em formato conversa (16:9, 1920x1080, 30 fps): o robo Tabi conta a historia
a uma personagem (normalmente o Tiago), com um painel ilustrado ao centro e baloes como legendas.

Uso: python3 tools/episodio_anim.py <pasta>/episodio.json [stills]
Escreve <pasta>/episodio.mp4, legendas.srt, miniatura.png, e preenche "description" no JSON (com capitulos).

Formato:
{
  "serie": "História da IA", "numero": 3, "titulo": "...", "header": "HISTÓRIA DA IA · EP. 3",
  "miniatura": {"linha1": "...", "linha2": "...", "destaque": "1966"},
  "music": 3, "velocidade": 1.12,
  "intro": "primeiro paragrafo da descricao", "fim": "fim da descricao", "tags": [...],
  "falas": [
    {"quem": null, "dur": 3.5, "rotulo": "MIT, Boston · 1966",
     "painel": {"tipo": "terminal", "topo": "IBM 7094"}, "terminal": [["pessoa", "..."]], "capitulo": "..."},
    {"quem": "tiago", "esq": "tiago", "texto": "..."},
    {"quem": "tabi", "dir": "tabi", "ecra": "onda", "texto": "..."}
  ]
}
"quem": null -> sem voz, dura "dur" segundos (ex.: abertura so com o terminal a escrever).
"painel" fica ate ser trocado. Tipos: terminal, titulo (kicker, titulo, sub), texto (titulo, sub), ano (valor, sub),
  computador, teatro (titulo, sub), sofa, livro (titulo, sub), chat, arquivo (titulo),
  fita (titulo, sub: maquina de Turing a funcionar), pessoas (lista [[nome, sub], ...], passo = segundos entre cartoes; silhuetas genericas, nunca retratos).
"terminal": linhas [["pessoa"|"eliza"|"<nome>", "texto"]] escritas ao longo da fala; acumulam enquanto o painel nao muda.
"capitulo": inicia um capitulo na descricao. Vozes e personagens: tools/anim.py e tools/personagens.py.
"""
import json, math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim as A, music, personagens, voz, youtube

W, H, FPS = 1920, 1080, 30
B, L, D, WH = (47, 91, 255), (215, 255, 58), (16, 32, 79), (255, 255, 255)
BASE_Y = 1050
X = {"esq": 290, "dir": 1630}
ALT = 560  # altura do Tabi; as pessoas ficam proporcionais
PX0, PY0, PX1, PY1 = 500, 110, 1420, 640  # painel central
BX0, BX1, BY1 = 480, 1440, 1040  # baloes
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
f = lambda w, s: ImageFont.truetype(os.path.join(FD, f"Sora-{w}.ttf"), s)
mono = lambda s, b=False: ImageFont.truetype(os.path.join(FD, "DejaVuSansMono-Bold.ttf" if b else "DejaVuSansMono.ttf"), s)
ease = A.ease


def wrap(d, txt, fnt, maxw): return A.wrap(d, txt, fnt, maxw)


# ---------- paineis ----------
def p_base(d, fill=WH):
    d.rounded_rectangle([PX0, PY0, PX1, PY1], 36, fill=fill, outline=D, width=7)


def centro_textos(d, linhas, y0=None):
    """linhas: [(texto, fonte, cor, espaco)] centradas no painel."""
    blocos = []
    for txt, fnt, cor, esp in linhas:
        for l in wrap(d, txt, fnt, PX1 - PX0 - 120): blocos.append((l, fnt, cor, esp))
    alt = sum(e for *_, e in blocos)
    y = y0 if y0 is not None else (PY0 + PY1) / 2 - alt / 2
    for l, fnt, cor, esp in blocos:
        d.text(((PX0 + PX1) / 2, y + esp / 2), l, font=fnt, fill=cor, anchor="mm"); y += esp


def painel(im, p, t, tt, term):
    d = ImageDraw.Draw(im); tipo = p["tipo"]
    if tipo == "terminal":
        p_base(d, D)
        d.rectangle([PX0 + 4, PY0 + 4, PX1 - 4, PY0 + 60], fill=(30, 50, 110))
        for i, c in enumerate([(255, 95, 95), (255, 200, 60), (120, 220, 120)]):
            d.ellipse([PX0 + 30 + i * 34, PY0 + 22, PX0 + 50 + i * 34, PY0 + 42], fill=c)
        d.text(((PX0 + PX1) / 2, PY0 + 32), p.get("topo", "TERMINAL"), font=mono(26, True), fill=(180, 195, 255), anchor="mm")
        y = PY0 + 90; fn = mono(34); fb = mono(34, True); vis = []
        for quem, txt, ini, fim in term:
            if tt < ini: continue
            n = len(txt) if tt >= fim else int(len(txt) * (tt - ini) / max(0.01, fim - ini))
            vis.append((quem, txt[:n], tt < fim))
        lh = 46; maxl = 9
        linhas = []
        for quem, txt, a_escrever in vis:
            eliza = quem != "pessoa"
            pref = "" if eliza else "> "
            fnt = fb if eliza else fn
            ls = wrap(d, pref + txt, fnt, PX1 - PX0 - 90) if txt else [pref]
            for k, l in enumerate(ls): linhas.append((l, fnt, L if eliza else WH, a_escrever and k == len(ls) - 1))
            linhas.append(("", fn, WH, False))
        for l, fnt, cor, cursor in linhas[-maxl:]:
            d.text((PX0 + 45, y), l, font=fnt, fill=cor)
            if cursor and int(tt * 3) % 2 == 0:
                x = PX0 + 45 + d.textlength(l, font=fnt) + 4
                d.rectangle([x, y + 4, x + 18, y + 38], fill=cor)
            y += lh
        if not vis and int(tt * 2) % 2 == 0:
            d.rectangle([PX0 + 45, y + 4, PX0 + 63, y + 38], fill=WH)
    elif tipo == "titulo":
        p_base(d, D)
        centro_textos(d, [(p.get("kicker", ""), f(800, 32), L, 60), (p.get("titulo", ""), f(800, 78), WH, 92), (p.get("sub", ""), f(600, 38), (200, 210, 255), 60)])
    elif tipo == "texto":
        p_base(d, B)
        centro_textos(d, [(p.get("titulo", ""), f(800, 76), WH, 92), (p.get("sub", ""), f(600, 40), L, 60)])
    elif tipo == "ano":
        p_base(d, B)
        val = youtube.contar(p["valor"], t)
        centro_textos(d, [(val, f(800, 190), L, 210), (p.get("sub", ""), f(600, 42), WH, 64)])
    elif tipo == "computador":
        p_base(d, (226, 233, 255))
        d.rectangle([PX0 + 40, PY1 - 70, PX1 - 40, PY1 - 40], fill=(200, 210, 245))
        for k in range(4):
            x0 = PX0 + 70 + k * 210; x1 = x0 + 180
            d.rounded_rectangle([x0, PY0 + 70, x1, PY1 - 60], 12, fill=(150, 165, 205), outline=D, width=5)
            if k % 2 == 0:  # unidades de fita
                for j, cy in enumerate((PY0 + 170, PY0 + 330)):
                    cx = (x0 + x1) / 2; r = 58
                    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(60, 70, 100), outline=D, width=4)
                    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(200, 205, 220))
                    ang = tt * (3.0 if j == 0 else -2.4) + k
                    for s in range(3):
                        a = ang + s * 2.094
                        d.line([cx + 18 * math.cos(a), cy + 18 * math.sin(a), cx + 50 * math.cos(a), cy + 50 * math.sin(a)], fill=(200, 205, 220), width=6)
            else:  # paineis de luzes
                for r_ in range(5):
                    for c_ in range(4):
                        on = (int(tt * 4) + r_ * 3 + c_ * 7 + k) % 5 < 2
                        cx = x0 + 35 + c_ * 37; cy = PY0 + 120 + r_ * 60
                        d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=L if on else (90, 100, 130))
        d.text(((PX0 + PX1) / 2, PY0 + 36), p.get("topo", "Um computador dos anos 60"), font=f(800, 32), fill=D, anchor="mm")
    elif tipo == "teatro":
        p_base(d, (40, 20, 40))
        cx = (PX0 + PX1) / 2
        luz = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(luz)
        ld.polygon([(cx - 60, PY0 + 10), (cx + 60, PY0 + 10), (cx + 260, PY1 - 60), (cx - 260, PY1 - 60)], fill=(255, 240, 170, 60))
        im.paste(luz, (0, 0), luz); d = ImageDraw.Draw(im)
        d.rectangle([PX0 + 10, PY1 - 70, PX1 - 10, PY1 - 10], fill=(120, 70, 40))
        ab = 0.85 + 0.15 * ease(t / 1.2)
        for lado in (0, 1):
            for k in range(5):
                w_ = 230 * ab / 5
                x = PX0 + 10 + k * w_ if lado == 0 else PX1 - 10 - (k + 1) * w_
                d.rectangle([x, PY0 + 8, x + w_, PY1 - 70], fill=(200, 40, 60) if k % 2 == 0 else (170, 30, 50))
        d.rectangle([PX0 + 8, PY0 + 8, PX1 - 8, PY0 + 60], fill=(170, 30, 50))
        centro_textos(d, [(p.get("titulo", ""), f(800, 70), WH, 84), (p.get("sub", ""), f(600, 36), L, 54)], y0=PY0 + 200)
    elif tipo == "sofa":
        p_base(d, (226, 233, 255))
        y = PY1 - 120
        d.rounded_rectangle([PX0 + 180, y - 170, PX0 + 620, y - 20], 40, fill=(150, 90, 70), outline=D, width=6)
        d.rounded_rectangle([PX0 + 140, y - 80, PX0 + 660, y + 30], 30, fill=(180, 110, 85), outline=D, width=6)
        d.rounded_rectangle([PX0 + 120, y - 120, PX0 + 200, y + 30], 25, fill=(150, 90, 70), outline=D, width=6)
        d.rounded_rectangle([PX0 + 600, y - 120, PX0 + 680, y + 30], 25, fill=(150, 90, 70), outline=D, width=6)
        d.rounded_rectangle([PX0 + 700, y - 200, PX0 + 840, y - 20], 10, fill=WH, outline=D, width=5)
        for k in range(4):
            if t > 0.4 + k * 0.5: d.line([PX0 + 720, y - 170 + k * 34, PX0 + 820, y - 170 + k * 34], fill=B, width=6)
        d.text(((PX0 + PX1) / 2, PY0 + 50), p.get("titulo", "DOCTOR"), font=f(800, 44), fill=D, anchor="mm")
        d.text(((PX0 + PX1) / 2, PY0 + 100), p.get("sub", ""), font=f(600, 32), fill=B, anchor="mm")
    elif tipo == "livro":
        p_base(d, (226, 233, 255))
        cx = (PX0 + PX1) / 2; bw, bh = 300, 400; x0 = cx - bw / 2; y0 = PY0 + 70 + (1 - ease(t / 0.6)) * 40
        d.rectangle([x0 + 16, y0 + 16, x0 + bw + 16, y0 + bh + 16], fill=(170, 180, 220))
        d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=B, outline=D, width=6)
        d.rectangle([x0, y0, x0 + 30, y0 + bh], fill=D)
        centro_textos(d, [(p.get("titulo", ""), f(800, 64), L, 80)], y0=y0 + 110)
        for k in range(4): d.line([x0 + 70, y0 + 240 + k * 28, x0 + bw - 40, y0 + 240 + k * 28], fill=(150, 175, 255), width=6)
        if p.get("sub"): d.text((cx, PY1 - 40), p["sub"], font=f(600, 32), fill=D, anchor="mm")
    elif tipo == "chat":  # telemovel a direita, titulo a esquerda (nunca por baixo do telemovel)
        p_base(d, (226, 233, 255))
        cx = PX1 - 230
        d.rounded_rectangle([cx - 170, PY0 + 30, cx + 170, PY1 - 20], 40, fill=D)
        d.rounded_rectangle([cx - 150, PY0 + 60, cx + 150, PY1 - 45], 24, fill=WH)
        msgs = [(1, 170), (0, 220), (1, 140), (0, 240), (1, 190)]
        y = PY0 + 90
        for k, (dele, w_) in enumerate(msgs):
            if t < 0.3 + k * 0.6: break
            x0 = cx - 130 if dele == 0 else cx + 130 - w_
            d.rounded_rectangle([x0, y, x0 + w_, y + 64], 22, fill=(225, 230, 245) if dele == 0 else B)
            y += 86
        if p.get("titulo"):
            larg = cx - 170 - PX0 - 90; tf = f(800, 54)
            ls = wrap(d, p["titulo"], tf, larg)
            y0 = (PY0 + PY1) / 2 - len(ls) * 66 / 2
            for i, l in enumerate(ls):
                d.text((PX0 + 50, y0 + i * 66), l, font=tf, fill=D)
            d.rounded_rectangle([PX0 + 50, y0 + len(ls) * 66 + 14, PX0 + 170, y0 + len(ls) * 66 + 24], 5, fill=B)
    elif tipo == "fita":  # maquina de Turing: fita de quadrados a deslizar sob a cabeca de leitura
        p_base(d, (226, 233, 255))
        d.text(((PX0 + PX1) / 2, PY0 + 50), p.get("titulo", "A máquina de Turing"), font=f(800, 40), fill=D, anchor="mm")
        cy = (PY0 + PY1) / 2 + 30; q = 96; passo = int(tt * 1.5); frac = (tt * 1.5) % 1
        desl = ease(min(1, frac / 0.4)) * q
        rnd = random.Random(7)
        simb = [rnd.choice("01 ") for _ in range(400)]
        for k in range(-7, 8):
            i = passo + k; x = (PX0 + PX1) / 2 + k * q - desl
            if x < PX0 + 20 or x + q > PX1 - 20: continue
            c = simb[i % 400] if (k != 0 or frac > 0.6) else ("1" if simb[i % 400] != "1" else "0")
            d.rectangle([x - q / 2, cy - q / 2, x + q / 2, cy + q / 2], fill=WH, outline=D, width=4)
            if c.strip(): d.text((x, cy), c, font=mono(56, True), fill=D, anchor="mm")
        cx = (PX0 + PX1) / 2
        d.rounded_rectangle([cx - q / 2 - 10, cy - q / 2 - 14, cx + q / 2 + 10, cy + q / 2 + 14], 14, outline=L, width=8)
        d.polygon([(cx - 30, cy - q / 2 - 70), (cx + 30, cy - q / 2 - 70), (cx, cy - q / 2 - 22)], fill=B, outline=D)
        d.text((cx, PY1 - 50), p.get("sub", "lê · escreve · avança, seguindo regras"), font=f(600, 30), fill=B, anchor="mm")
    elif tipo == "pessoas":  # cartoes com silhuetas genericas que aparecem um a um
        p_base(d, (226, 233, 255))
        ps = p["lista"]; n = len(ps); cw = (PX1 - PX0 - 60 - (n - 1) * 20) / n
        passo = p.get("passo", 3.0)
        for k, (nome, sub) in enumerate(ps):
            q = ease((t - k * passo) / 0.4)
            if q <= 0: continue
            x0 = PX0 + 30 + k * (cw + 20); y0 = PY0 + 40 + (1 - q) * 40
            d.rounded_rectangle([x0, y0, x0 + cw, PY1 - 40], 24, fill=WH, outline=D, width=5)
            cx = x0 + cw / 2
            d.ellipse([cx - 55, y0 + 50, cx + 55, y0 + 160], fill=(150, 165, 205))
            d.chord([cx - 95, y0 + 175, cx + 95, y0 + 365], 180, 360, fill=(150, 165, 205))
            d.rectangle([x0 + 5, y0 + 270, x0 + cw - 5, y0 + 275], fill=WH)
            for i, l in enumerate(wrap(d, nome, f(800, 30), cw - 30)):
                d.text((cx, y0 + 315 + i * 36), l, font=f(800, 30), fill=D, anchor="mm")
            d.text((cx, PY1 - 80), sub, font=f(600, 26), fill=B, anchor="mm")
    elif tipo == "arquivo":
        p_base(d, (226, 233, 255))
        cx = (PX0 + PX1) / 2; y = PY1 - 60
        sobe = ease(t / 1.0) * 150
        d.rectangle([cx - 160, y - 360 - sobe, cx + 120, y - 60 - sobe], fill=WH, outline=D, width=4)
        for k in range(8):
            d.line([cx - 130, y - 330 - sobe + k * 30, cx - 130 + random.Random(k).randint(80, 220), y - 330 - sobe + k * 30], fill=(120, 130, 160), width=6)
        d.polygon([(cx - 260, y - 200), (cx + 260, y - 200), (cx + 230, y), (cx - 230, y)], fill=(190, 140, 90), outline=D)
        d.rectangle([cx - 270, y - 230, cx + 270, y - 195], fill=(170, 120, 75), outline=D, width=4)
        d.rectangle([cx - 80, y - 150, cx + 80, y - 90], fill=WH, outline=D, width=3)
        d.text((cx, y - 120), "MIT", font=f(800, 34), fill=D, anchor="mm")
        if p.get("titulo"): d.text((cx, PY0 + 40), p["titulo"], font=f(800, 34), fill=D, anchor="mm")


def balao(im, txt, lado, aparece):
    d = ImageDraw.Draw(im); fnt = f(600, 44); lh = 58; pad = 34
    ls = wrap(d, txt, fnt, BX1 - BX0 - 2 * pad)
    bh = len(ls) * lh + 2 * pad - 6; by0 = BY1 - bh
    a = ease(aparece / 0.15)
    fill = L if lado == "dir" else WH
    camada = Image.new("RGBA", im.size, (0, 0, 0, 0)); c = ImageDraw.Draw(camada)
    al = int(255 * a)
    if lado == "dir": tail = [(BX1 - 6, BY1 - 110), (BX1 - 6, BY1 - 50), (BX1 + 70, BY1 - 70)]
    else: tail = [(BX0 + 6, BY1 - 110), (BX0 + 6, BY1 - 50), (BX0 - 70, BY1 - 70)]
    c.polygon(tail, fill=fill + (al,), outline=D + (al,))
    c.rounded_rectangle([BX0, by0, BX1, BY1], 40, fill=fill + (al,), outline=D + (al,), width=6)
    c.line([tail[0], tail[1]], fill=fill + (al,), width=10)
    for i, l in enumerate(ls):
        c.text(((BX0 + BX1) / 2, by0 + pad + i * lh + lh / 2 - 4), l, font=fnt, fill=D + (al,), anchor="mm")
    im.paste(camada, (0, 0), camada)


def fundo():
    g = np.linspace(0, 1, H)[:, None]
    c1, c2 = np.array([243, 245, 255]), np.array([214, 223, 255])
    arr = (c1 * (1 - g) + c2 * g).astype(np.uint8)
    im = Image.fromarray(np.repeat(arr[:, None, :], W, 1).reshape(H, W, 3))
    d = ImageDraw.Draw(im)
    d.rectangle([0, BASE_Y - 10, W, H], fill=(201, 212, 255)); d.line([0, BASE_Y - 10, W, BASE_Y - 10], fill=D, width=5)
    return im


def main(path, modo="render"):
    spec = json.load(open(path)); pasta = os.path.dirname(os.path.abspath(path))
    vel = spec.get("velocidade", 1.12); random.seed(5)
    estado = {"esq": None, "dir": None, "ecra": "grafico", "painel": None}
    falas, t, term, caps = [], 0.3, [], []
    for fl in spec["falas"]:
        if falas and any(l in fl and fl[l] != estado[l] for l in ("esq", "dir")): t += 0.5
        for k in estado:
            if k in fl: estado[k] = fl[k]
        if fl.get("quem"):
            a = A.gerar_voz(fl["quem"], fl["texto"], A.VEL.get(fl["quem"], vel)); dur = len(a) / 44100
        else:
            a = np.zeros(1, np.float32); dur = fl.get("dur", 3.0)
        if "painel" in fl: term = []; estado["painel_ini"] = t
        novas = fl.get("terminal", [])
        for k, (quem, txt) in enumerate(novas):
            ini = t + k * dur / max(1, len(novas)) + 0.1; fim = ini + min(len(txt) / 20, dur / max(1, len(novas)) - 0.2)
            term.append((quem, txt, ini, max(ini + 0.2, fim)))
        if fl.get("capitulo"): caps.append((t, fl["capitulo"]))
        falas.append(dict(estado, quem=fl.get("quem"), texto=voz.legenda(fl.get("texto", "")), ini=t, dur=dur, audio=a,
                          env=A.envelope(a) if fl.get("quem") else np.zeros(1), term=list(term), rotulo=fl.get("rotulo")))
        t += dur + (0.35 if fl.get("quem") else 0.1)
    total = t + 1.0
    lados = {"esq": [], "dir": []}
    for fl in falas:
        for lado in lados:
            if not lados[lado] or lados[lado][-1][1] != fl[lado]:
                lados[lado].append((fl["ini"] - (0.3 if fl is falas[0] else 0.6), fl[lado]))
    nec = set()
    for nome in {fl[l] for fl in falas for l in ("esq", "dir") if fl[l]}:
        for boca in (0, 1, 2):
            for olhos in (True, False):
                if nome == "tabi":
                    for e in ("grafico", "onda", "telefone", "check", "alerta"): nec.add((nome, boca, olhos, e, False))
                else: nec.add((nome, boca, olhos, "", False))
    fator = ALT / (380 * A.ESCALA)
    spr = {k: v.resize((int(v.width * fator), int(v.height * fator)), Image.LANCZOS) for k, v in A.sprites(nec).items()}
    base = fundo()
    piscar = {n: sorted(random.uniform(0, total) for _ in range(int(total / 3) + 2)) for n in personagens.TAMANHO}

    def fala_em(tt):
        cur = falas[0]
        for fl in falas:
            if tt >= fl["ini"] - 0.3: cur = fl
        return cur

    def quadro(n):
        tt = n / FPS; im = base.copy(); d = ImageDraw.Draw(im); fl = fala_em(tt)
        hf = f(800, 26); hw = d.textlength(spec["header"], font=hf) + 50
        d.rounded_rectangle([40, 30, 40 + hw, 80], 25, fill=D); d.text((65, 41), spec["header"], font=hf, fill=L)
        d.rounded_rectangle([W - 340, 50, W - 40, 58], 4, fill=(170, 185, 240))
        d.rounded_rectangle([W - 340, 50, W - 340 + int(300 * tt / total), 58], 4, fill=B)
        if fl["painel"]:
            ini_p = next(f_["ini"] for f_ in falas if f_["painel"] is fl["painel"])
            k = ease((tt - ini_p + 0.3) / 0.35)
            camada = Image.new("RGB", (W, H)); camada.paste(im)
            painel(camada, fl["painel"], tt - ini_p, tt, fl["term"])
            if k < 1:
                im = Image.blend(im, camada, k)
            else: im = camada
            d = ImageDraw.Draw(im)
        if fl.get("rotulo"):
            rf = f(800, 30); rw = d.textlength(fl["rotulo"], font=rf) + 50; cx = (PX0 + PX1) / 2
            d.rounded_rectangle([cx - rw / 2, 30, cx + rw / 2, 82], 26, fill=L, outline=D, width=4)
            d.text((cx, 56), fl["rotulo"], font=rf, fill=D, anchor="mm")
        for lado, hist in lados.items():
            idx = max([i for i, (t0, _) in enumerate(hist) if t0 <= tt] or [0])
            t0, nome = hist[idx]; ant = hist[idx - 1][1] if idx > 0 else None
            p = (tt - t0) / 0.5; sinal = -1 if lado == "esq" else 1; desenhos = []
            if p < 1 and ant: desenhos.append((ant, X[lado] + sinal * 700 * ease(p / 0.7)))
            if nome:
                entra = 1 if (idx == 0 and t0 <= 0) else ease(p)
                desenhos.append((nome, X[lado] + sinal * 700 * (1 - entra)))
            for nm, cx in desenhos:
                fala_agora = fl["quem"] == nm and fl["ini"] <= tt < fl["ini"] + fl["dur"]
                boca = 0
                if fala_agora:
                    i = int((tt - fl["ini"]) * FPS); v = fl["env"][min(i, len(fl["env"]) - 1)]
                    boca = 2 if v > 0.6 else 1 if v > 0.22 else 0
                olhos = not any(0 <= tt - q < 0.13 for q in piscar[nm])
                s = spr[(nm, boca, olhos, fl["ecra"], False)] if nm == "tabi" else spr[(nm, boca, olhos, "", False)]
                fase = 0 if lado == "esq" else 1.7
                bob = math.sin(tt * 2 * math.pi * 0.7 + fase) * 5 + (-abs(math.sin(tt * 2 * math.pi * 2.2)) * 9 if fala_agora else 0)
                sh = Image.new("RGBA", (260, 34), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([0, 0, 260, 34], fill=(16, 32, 79, 50))
                im.paste(sh, (int(cx - 130), BASE_Y - 26), sh)
                im.paste(s, (int(cx - s.width / 2), int(BASE_Y - s.height + bob)), s)
        if fl["quem"] and tt >= fl["ini"] - 0.12:
            lado = "esq" if fl["esq"] == fl["quem"] else "dir"
            balao(im, fl["texto"], lado, tt - (fl["ini"] - 0.12))
        return im

    # legendas, miniatura, descricao
    youtube.thumbnail(spec, os.path.join(pasta, "miniatura.png"))
    with open(os.path.join(pasta, "legendas.srt"), "w") as fs:
        k = 1
        for fl in falas:
            if fl["quem"]:
                fs.write(f"{k}\n{youtube.srt_time(fl['ini'])} --> {youtube.srt_time(fl['ini'] + fl['dur'])}\n{fl['texto']}\n\n"); k += 1
    linhas = [f"{int(c//60):02d}:{int(c%60):02d} {n}" for c, n in [(0.0 if i == 0 else c, n) for i, (c, n) in enumerate(caps)]]
    spec["description"] = spec.get("intro", "") + "\n\nCapítulos:\n" + "\n".join(linhas) + "\n\n" + spec.get("fim", "")
    json.dump(spec, open(path, "w"), ensure_ascii=False, indent=1)
    nq = int(total * FPS)
    if modo == "stills":
        os.makedirs("/tmp/ep_stills", exist_ok=True)
        for i, fl in enumerate(falas):
            quadro(int((fl["ini"] + fl["dur"] * 0.7) * FPS)).save(f"/tmp/ep_stills/{i:02d}.png")
        print("stills", len(falas), "duracao", round(total, 1)); print("\n".join(linhas)); return
    work = "/tmp/ep_work"; os.makedirs(work, exist_ok=True); tmp = f"{work}/v.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-tune", "animation", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for n in range(nq): p.stdin.write(quadro(n).tobytes())
    p.stdin.close()
    if p.wait() != 0: sys.exit("falhou o video")
    # audio: vozes + teclado do terminal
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
    with wave.open(f"{work}/voz.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100)
        w.writeframes((np.clip(pista, -1, 1) * 32767).astype(np.int16).tobytes())
    music.make(total, f"{work}/m.wav", spec.get("music", 0))
    saida = os.path.join(pasta, "episodio.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", f"{work}/voz.wav", "-i", f"{work}/m.wav",
                    "-filter_complex", "[2:a]volume=0.08[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                    "-t", f"{total:.2f}", saida + ".tmp.mp4"], check=True)
    os.replace(saida + ".tmp.mp4", saida)
    print(f"episodio.mp4 ({total:.0f}s) em {pasta}"); print("\n".join(linhas))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "render")
