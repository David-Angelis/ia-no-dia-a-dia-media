"""Paineis da serie «IA à prova» (mesma area e mesmo estilo dos paineis de tools/episodio_anim.py, chamado por tools/episodio3d.py).

Os elementos aparecem um a um: em cada fala, "passo": N mostra os N primeiros elementos do painel (animados ao aparecer).
Tipos ("tipo"):
  mensagens  contacto, msgs [texto, ...]                              conversa no telemovel
  folhas     lista [[titulo, sub], ...]                               folhas de papel lado a lado
  captura    ficheiro (imagem na pasta do episodio), nota             imagem REAL do teste; sem ficheiro: aviso «por filmar»
             ou lista [[detetor, ficheiro], ...]: uma imagem de cada vez, com o nome do detetor (a do ultimo "passo")
  placar     colunas [detetor, ...], linhas [[texto, [r1, r2, r3]]]   resultados; r = "IA", "Humano", "87% IA"... ou null (por filmar)
  folha      titulo, linhas [...], escondida                          passo 1: revela a ordem escondida
  turma      total, marcados, texto, texto2                           passo 1: marcados a vermelho; passo 2: um muda para lima
  duelo      lista [[nome, valor, "mau"|"bom"], ...], carimbo         cartoes com percentagens; o ultimo passo poe o carimbo
  veredicto  lista [[pergunta, resposta, "bom"|"mau"], ...]           carimbos grandes
  versoes    titulo, lista [[hora, texto], ...], marca (indice)       historico de versoes; o ultimo passo destaca "marca"
"""
import os
from PIL import Image, ImageDraw, ImageFont

FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
B, L, D, WH = (47, 91, 255), (215, 255, 58), (16, 32, 79), (255, 255, 255)
CLARO, CINZA, VERM, VERDE = (226, 233, 255), (150, 165, 205), (226, 58, 70), (46, 150, 90)
X0, Y0, X1, Y1 = 500, 110, 1420, 640
TIPOS = {"mensagens", "folhas", "captura", "placar", "folha", "turma", "duelo", "veredicto", "versoes"}
_F = {}


def f(w, s):
    if (w, s) not in _F: _F[w, s] = ImageFont.truetype(os.path.join(FD, f"Sora-{w}.ttf"), s)
    return _F[w, s]


def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def mistura(a, b, k): return tuple(round(x + (y - x) * k) for x, y in zip(a, b))


def wrap(d, txt, fnt, larg):
    out, cur = [], ""
    for p in txt.split():
        n = (cur + " " + p).strip()
        if cur and d.textlength(n, font=fnt) > larg: out.append(cur); cur = p
        else: cur = n
    return out + [cur]


def caber(d, txt, peso, tam, larg):
    while tam > 18 and d.textlength(txt, font=f(peso, tam)) > larg: tam -= 2
    return f(peso, tam)


def carimbo(im, txt, cx, cy, k, cor, tam=70, ang=-7):
    """Carimbo que cai: comeca maior e transparente, assenta em k = 1."""
    if k <= 0: return
    fnt = f(800, tam); w = int(fnt.getlength(txt)) + 80; h = tam + 60
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([4, 4, w - 5, h - 5], 20, fill=(255, 255, 255, 240), outline=cor, width=9)
    d.text((w / 2, h / 2), txt, font=fnt, fill=cor, anchor="mm")
    e = 1 + (1 - ease(k)) * 0.9
    c = c.resize((int(w * e), int(h * e)), Image.LANCZOS).rotate(-ang, expand=True, resample=Image.BICUBIC)
    c.putalpha(c.getchannel("A").point(lambda v: int(v * min(1, k * 2))))
    im.paste(c, (int(cx - c.width / 2), int(cy - c.height / 2)), c)


def desenhar(im, p, tt, passos, pasta=""):
    d = ImageDraw.Draw(im); tipo = p["tipo"]; cx = (X0 + X1) / 2

    def k(i, dur=0.35):
        """0..1: quanto o elemento i (a partir de 1) ja apareceu."""
        for t0, n in passos:
            if n >= i: return max(0.0, min(1.0, (tt - t0) / dur))
        return 0.0
    base = lambda cor: d.rounded_rectangle([X0, Y0, X1, Y1], 36, fill=cor, outline=D, width=7)

    if tipo == "mensagens":
        base(CLARO)
        d.rounded_rectangle([X0 + 4, Y0 + 4, X1 - 4, Y0 + 104], 32, fill=B); d.rectangle([X0 + 4, Y0 + 60, X1 - 4, Y0 + 104], fill=B)
        d.ellipse([X0 + 34, Y0 + 20, X0 + 102, Y0 + 88], fill=L); d.text((X0 + 68, Y0 + 54), p["contacto"][0], font=f(800, 40), fill=D, anchor="mm")
        d.text((X0 + 126, Y0 + 54), p["contacto"], font=f(800, 38), fill=WH, anchor="lm")
        y = Y0 + 134; fnt = f(600, p.get("letra", 44)); lh = round(p.get("letra", 44) * 1.3)
        for i, m in enumerate(p["msgs"], 1):
            q = k(i)
            if q <= 0: break
            ls = [l for parte in m.split("\n") for l in wrap(d, parte, fnt, 720)]; w = max(d.textlength(l, font=fnt) for l in ls) + 64; h = len(ls) * lh + 36; dy = (1 - ease(q)) * 40
            d.rounded_rectangle([X0 + 36, y + dy, X0 + 36 + w, y + dy + h], 30, fill=WH, outline=D, width=4)
            for j, l in enumerate(ls): d.text((X0 + 68, y + dy + 18 + j * lh + lh / 2), l, font=fnt, fill=VERM if "%" in l else D, anchor="lm")
            y += h + 22
    elif tipo == "folhas":
        base(B); n = len(p["lista"]); cw = 264; esp = (X1 - X0 - n * cw) / (n + 1)
        for i, (tit, sub) in enumerate(p["lista"], 1):
            q = ease(k(i, .4))
            if q <= 0: continue
            x = X0 + esp * i + cw * (i - 1); y = Y0 + 62 - (1 - q) * 120
            d.rectangle([x + 10, y + 10, x + cw + 10, y + 410], fill=D); d.rectangle([x, y, x + cw, y + 400], fill=WH, outline=D, width=5)
            for j in range(6): d.line([x + 28, y + 44 + j * 34, x + cw - (28 if j % 3 else 80), y + 44 + j * 34], fill=CINZA, width=9)
            ls = wrap(d, tit, f(800, 36), cw - 24)
            for j, l in enumerate(ls): d.text((x + cw / 2, y + 282 + j * 42 - (len(ls) - 1) * 14), l, font=f(800, 36), fill=D, anchor="mm")
            d.text((x + cw / 2, y + 364), sub, font=caber(d, sub, 600, 29, cw - 24), fill=B, anchor="mm")
    elif tipo == "captura":
        cam = os.path.join(pasta, p["ficheiro"]) if p.get("ficheiro") else ""
        base(D)
        if p.get("lista"):
            v = max([n for t0, n in passos if tt >= t0] or [0])
            if v:
                nome, fich = p["lista"][v - 1]; q = ease(k(v, .3)); g = Image.open(os.path.join(pasta, fich)).convert("RGB")
                d.text((cx, Y0 + 52), nome, font=f(800, 46), fill=L, anchor="mm")
                lw, lh = X1 - X0 - 50, Y1 - Y0 - 120; e = min(lw / g.width, lh / g.height) * (.92 + .08 * q); g = g.resize((int(g.width * e), int(g.height * e)), Image.LANCZOS)
                m = Image.new("L", g.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, g.width - 1, g.height - 1], 22, fill=int(255 * q))
                im.paste(g, (int(cx - g.width / 2), int(Y0 + 92 + lh / 2 - g.height / 2)), m)
            return
        if cam:                                                 # se o ficheiro indicado nao existir, falha: nunca publicar o aviso por engano
            g = Image.open(cam).convert("RGB"); lw, lh = X1 - X0 - 40, Y1 - Y0 - 40; e = min(lw / g.width, lh / g.height)
            g = g.resize((int(g.width * e), int(g.height * e)), Image.LANCZOS); im.paste(g, (int(cx - g.width / 2), int((Y0 + Y1) / 2 - g.height / 2)))
        else:
            d.rounded_rectangle([X0 + 34, Y0 + 34, X1 - 34, Y1 - 34], 24, outline=L, width=5)
            d.text((cx, Y0 + 180), "POR FILMAR", font=f(800, 78), fill=L, anchor="mm")
            for j, l in enumerate(wrap(d, p.get("nota", ""), f(600, 42), X1 - X0 - 160)): d.text((cx, Y0 + 290 + j * 54), l, font=f(600, 42), fill=WH, anchor="mm")
    elif tipo == "placar":
        base(WH); cw0 = 290; n = len(p["colunas"]); cw = (X1 - X0 - cw0 - 30) / n; rh = 132
        for j, c in enumerate(p["colunas"]): d.text((X0 + cw0 + cw * (j + .5), Y0 + 62), c, font=caber(d, c, 800, 34, cw - 10), fill=B, anchor="mm")
        for i, (nome, res) in enumerate(p["linhas"]):
            y = Y0 + 108 + i * (rh + 4); d.line([X0 + 30, y, X1 - 30, y], fill=CLARO, width=5)
            ls = wrap(d, nome, f(800, 34), cw0 - 40)
            for j, l in enumerate(ls): d.text((X0 + 34, y + rh / 2 + (j - (len(ls) - 1) / 2) * 40), l, font=f(800, 34), fill=D, anchor="lm")
            for j, r in enumerate(res):
                a, b = X0 + cw0 + cw * j + 8, X0 + cw0 + cw * (j + 1) - 8; q = k(i + 1, .3 + .35 * j) if r else 0; q = ease(max(0, (q * (.3 + .35 * j) - .35 * j) / .3))
                cor = CLARO if q <= 0 else mistura(CLARO, VERM if "IA" in r else VERDE if "umano" in r else CINZA, q)
                d.rounded_rectangle([a, y + 16, b, y + rh - 12], 20, fill=cor)
                t_ = r if q > .5 else "?"
                d.text(((a + b) / 2, y + rh / 2 + 2), t_, font=caber(d, t_, 800, 44, b - a - 16), fill=WH if q > .5 else CINZA, anchor="mm")
    elif tipo == "folha":
        base(WH); d.text((X0 + 60, Y0 + 66), p["titulo"], font=f(800, 40), fill=B, anchor="lm"); y = Y0 + 124
        for l in p["linhas"]:
            for q_ in wrap(d, l, f(600, 42), X1 - X0 - 120): d.text((X0 + 60, y), q_, font=f(600, 42), fill=D); y += 56
        q = k(1, .9); y += 28; ls = wrap(d, p["escondida"], f(800, 46), X1 - X0 - 160)
        if q > 0:                                               # a selecao passa por cima e revela as letras brancas
            for j, l in enumerate(ls):
                yy = y + j * 70; qq = max(0, min(1, q * len(ls) - j)); w = d.textlength(l, font=f(800, 46)) + 40
                if qq <= 0: continue
                cam = Image.new("RGB", (int(w), 66), B); ImageDraw.Draw(cam).text((20, 33), l, font=f(800, 46), fill=WH, anchor="lm")
                im.paste(cam.crop((0, 0, max(1, int(w * qq)), 66)), (X0 + 50, int(yy)))
    elif tipo == "turma":
        base(CLARO); n = p["total"]; cols = 12; s = 66; ls = -(-n // cols); x0 = cx - (cols - 1) * s / 2; y0 = Y0 + 84
        for i in range(n):
            x, y = x0 + (i % cols) * s, y0 + (i // cols) * 100; q = max(0, min(1, k(1, 1.4) * 1.4 / .25 - i * .032 / .25)) if i < p["marcados"] else 0
            cor = mistura(CINZA, VERM, q)
            if i == 6: cor = mistura(cor, L, ease(k(2)))
            c = 1 + (.35 * ease(k(2)) if i == 6 else 0)
            d.ellipse([x - 16 * c, y - 34 * c, x + 16 * c, y - 2 * c], fill=cor, outline=D, width=3); d.pieslice([x - 26 * c, y + 2 * c, x + 26 * c, y + 62 * c], 180, 360, fill=cor, outline=D, width=3)
        y = y0 + ls * 100 + 24
        if k(1) > 0: d.text((cx, y), p["texto"], font=caber(d, p["texto"], 800, 58, X1 - X0 - 80), fill=VERM, anchor="mm")
        if k(2) > 0: d.text((cx, y + 74), p["texto2"], font=caber(d, p["texto2"], 800, 44, X1 - X0 - 80), fill=D, anchor="mm")
    elif tipo == "duelo":
        base(D); n = len(p["lista"]); cw = (X1 - X0 - 40 - 20 * (n - 1)) / n
        for i, (nome, val, tom) in enumerate(p["lista"], 1):
            q = ease(k(i))
            if q <= 0: continue
            x = X0 + 20 + (i - 1) * (cw + 20); y = Y0 + 60 + (1 - q) * 60; cor = VERM if tom == "mau" else VERDE
            d.rounded_rectangle([x, y, x + cw, y + 400], 28, fill=WH, outline=cor, width=9)
            for j, l in enumerate(wrap(d, nome, f(800, 32), cw - 40)): d.text((x + cw / 2, y + 56 + j * 40), l, font=f(800, 32), fill=D, anchor="mm")
            d.text((x + cw / 2, y + 225), val, font=caber(d, val, 800, 120, cw - 30), fill=cor, anchor="mm")
            d.text((x + cw / 2, y + 330), "IA", font=f(800, 56), fill=cor, anchor="mm")
        if p.get("carimbo"): carimbo(im, p["carimbo"], cx, (Y0 + Y1) / 2 + 30, k(n + 1, .3), VERDE, 62)
    elif tipo == "veredicto":
        base(D); d.text((cx, Y0 + 62), p.get("titulo", "VEREDICTO"), font=f(800, 44), fill=L, anchor="mm")
        for i, (perg, resp, tom) in enumerate(p["lista"], 1):
            y = Y0 + 200 + (i - 1) * 190; q = k(i, .3)
            if q <= 0: continue
            ls = wrap(d, perg, f(800, 52), 500)
            for j, l in enumerate(ls): d.text((X0 + 60, y + (j - (len(ls) - 1) / 2) * 62), l, font=f(800, 52), fill=WH, anchor="lm")
            carimbo(im, resp, X1 - 170, y, q, VERDE if tom == "bom" else VERM, 76, -5)
    elif tipo == "versoes":
        base(WH); d.text((X0 + 50, Y0 + 60), p["titulo"], font=f(800, 40), fill=B, anchor="lm"); n = len(p["lista"]); lh = 400 / n
        for i, (hora, txt) in enumerate(p["lista"], 1):
            q = ease(k(i) if i <= 1 else max(0, min(1, k(1, .35 * n) * n - (i - 1))))
            if q <= 0: continue
            y = Y0 + 112 + (i - 1) * lh; m = ease(k(2)) if i - 1 == p.get("marca") else 0
            if m > 0: d.rounded_rectangle([X0 + 28, y + 2, X0 + 28 + (X1 - X0 - 56) * m, y + lh - 4], 18, fill=L)
            if i < n: d.line([X0 + 70, y + lh / 2, X0 + 70, y + lh * 1.5], fill=CINZA, width=5)
            d.ellipse([X0 + 56, y + lh / 2 - 14, X0 + 84, y + lh / 2 + 14], fill=B, outline=D, width=3)
            d.text((X0 + 110, y + lh / 2), hora, font=f(800, 38), fill=D, anchor="lm")
            d.text((X0 + 260, y + lh / 2), txt, font=caber(d, txt, 600, 36, X1 - X0 - 300), fill=D, anchor="lm")
