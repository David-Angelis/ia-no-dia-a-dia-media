"""Gera os slides PNG (1080x1350) de um carrossel a partir de um ficheiro JSON.
Estilo C: azul vibrante (#2F5BFF), acento verde-lima (#D7FF3A), fonte Sora (tools/fonts).

Uso: python3 tools/carrossel.py <pasta-do-dia>/carrossel.json
Escreve <pasta-do-dia>/carrossel-1.png ... carrossel-N.png

Versao 3 (atual, usar sempre nos posts novos): "versao": 3 -> ver tools/carrossel_v3.py (degrades, vidro, Fluent Emoji).

Versao 2 (ilustrada, antiga):
  cover: + "tabi_diz": "frase curta do robo Tabi" (opcional) -> Tabi grande na capa com balao
  tip:   + um visual no topo, a escolher:
         "icone": nome de tools/ilustracoes.py (mao, texto, fundo, pele, sombra, lupa, alerta, check, proibido,
                  telefone, email, cadeado, escudo, lampada, olho, video, voz, chat, dinheiro, calendario,
                  relogio, familia, documento, grafico), com "etiqueta": "texto curto" opcional
         "chat": [["eu", "pergunta"], ["ia", "resposta"], ...]   (conversa com um assistente, max 4 linhas)
         "sms": {"de": "remetente", "texto": "mensagem"}          (ecra de telemovel com uma mensagem)
         "comparar": {"mau": "...", "bom": "..."}                 (evita / melhor, lado a lado)
  end:   Tabi a acenar ao lado do apelo final.

Formato do JSON:
{
  "slides": [
    {"kind": "cover", "kicker": "...", "title": "...", "sub": "texto com [destaque] entre parenteses retos"},
    {"kind": "tip", "num": "01", "title": "...", "body": "...",
     "bad": "...", "good": "...",          (opcional: par Evita / Melhor)
     "try": "...",                          (opcional: caixa Experimenta)
     "chips": ["...", "..."]},              (opcional)
    {"kind": "prompt", "num": "01", "title": "...", "prompt": "texto com [campos a preencher]", "body": "quando usar"},  (tema trabalho)
    {"kind": "end", "kicker": "...", "title": "...", "body": "...", "cta1": "...", "cta2": "..."}
  ],
  "tema": "dia" | "trabalho" | "alerta",   (opcional: cores da serie; trabalho = fundo claro, alerta = fundo escuro)
  "versao": 2,                             (recomendado: layout ilustrado, ver abaixo)
  "alts": ["texto alternativo de cada slide", ...],
  "caption": "legenda do post"
}
"""
import asyncio, html, json, os, re, sys
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HANDLE = "@ia.no.dia.a.dia"
BG = "#2F5BFF"; CARD = "#4A70FF"; ACC = "#D7FF3A"; DARK = "#10204F"; TXT = "#FFFFFF"; MUTED = "#E3E9FF"; DIM = "#6F8EFF"
FONTS = "file://" + os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts") + "/"
CSS = f"""<style>
@font-face{{font-family:'Sora';src:url('{FONTS}Sora-400.ttf');font-weight:400}}
@font-face{{font-family:'Sora';src:url('{FONTS}Sora-600.ttf');font-weight:600}}
@font-face{{font-family:'Sora';src:url('{FONTS}Sora-800.ttf');font-weight:800}}
@font-face{{font-family:'Mono';src:url('{FONTS}DejaVuSansMono.ttf')}}
body{{margin:0}}</style>"""
TEMA = "dia"
VERSAO = 1

def usar_tema(t):
    """«trabalho»: fundo claro (papel), texto azul-escuro, cartoes de prompt escuros."""
    global BG, CARD, TXT, MUTED, DIM, TEMA
    TEMA = t
    if t == "trabalho":
        BG = "#F4F2EC"; CARD = "#FFFFFF"; TXT = DARK; MUTED = "#3A4A80"; DIM = "#CBD1E6"
    elif t == "alerta":
        BG = DARK; CARD = "#22357A"; TXT = "#FFFFFF"; MUTED = "#C9D4FF"; DIM = "#3A4E8F"

MALA = ('<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" '
        'stroke-linejoin="round"><rect x="3" y="7" width="18" height="13" rx="2"></rect><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2"></path>'
        '<path d="M3 13h18"></path></svg>')
COPIAR = ('<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#D7FF3A" stroke-width="2.2" stroke-linecap="round" '
          'stroke-linejoin="round"><rect x="9" y="9" width="12" height="12" rx="2"></rect><path d="M5 15V5a2 2 0 0 1 2-2h8"></path></svg>')

def prompt_box(texto):
    t = re.sub(r"\[(.+?)\]", lambda m: f'<span style="color:{ACC}">[{m.group(1)}]</span>', e(texto))
    return (f'<div style="background:{DARK};border-radius:32px;padding:34px 40px;display:flex;flex-direction:column;gap:22px;'
            f'box-shadow:0 14px 0 #C9D2F2">'
            f'<div style="display:flex;justify-content:space-between;align-items:center">'
            f'<span style="display:flex;gap:12px;align-items:center"><span style="width:16px;height:16px;border-radius:8px;background:#FF6B6B"></span>'
            f'<span style="width:16px;height:16px;border-radius:8px;background:#FFC93C"></span><span style="width:16px;height:16px;border-radius:8px;background:#7BE07B"></span>'
            f'<span style="margin-left:14px;font-size:24px;font-weight:800;letter-spacing:3px;color:{ACC}">COPIA ESTE PROMPT</span></span>{COPIAR}</div>'
            f'<div style="font-family:Mono,monospace;font-size:37px;line-height:1.45;color:#FFFFFF">{t}</div></div>')

def arrow(size=44):
    return (f'<span style="width:96px;height:96px;border-radius:48px;background:{ACC};display:flex;align-items:center;justify-content:center">'
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{DARK}" stroke-width="2.6" stroke-linecap="round" '
            'stroke-linejoin="round"><path d="M5 12h14"></path><path d="M13 6l6 6-6 6"></path></svg></span>')

e = html.escape
def hl(s):
    cor = "#2F5BFF" if TEMA == "trabalho" else ACC
    return re.sub(r"\[(.+?)\]", lambda m: f'<span style="color:{cor};font-weight:600">{m.group(1)}</span>', e(s))

def frame(inner, i, n, cover=False):
    pills = "".join(f'<span style="width:{56 if k == i else 18}px;height:10px;border-radius:5px;background:{ACC if k == i else DIM}"></span>'
                    for k in range(1, n + 1))
    top = (f'<div style="display:flex;justify-content:space-between;align-items:center;font-size:28px;font-weight:600;color:{MUTED}">'
           f'<span>{HANDLE}</span><span style="display:flex;gap:10px">{pills}</span></div>')
    if i == n: foot = "<div></div>"
    elif cover: foot = (f'<div style="display:flex;justify-content:space-between;align-items:center">'
                        f'<span style="font-size:28px;font-weight:600;color:{MUTED}">Desliza para ver</span>{arrow()}</div>')
    else: foot = f'<div style="display:flex;justify-content:flex-end">{arrow()}</div>'
    return (f'<div style="width:1080px;height:1350px;box-sizing:border-box;padding:88px 96px;background:{BG};color:{TXT};'
            f'display:flex;flex-direction:column;justify-content:space-between;font-family:Sora,sans-serif">'
            f'{top}<div style="display:flex;flex-direction:column;gap:40px">{inner}</div>{foot}</div>')

def box(label, text, lime):
    bg, col = (ACC, DARK) if lime else (CARD, TXT)
    return (f'<div style="background:{bg};color:{col};border-radius:32px;padding:30px 36px;display:flex;flex-direction:column;gap:10px">'
            f'<span style="font-size:24px;font-weight:800;letter-spacing:2px;text-transform:uppercase">{label}</span>'
            f'<span style="font-size:34px;line-height:1.35;font-weight:{600 if lime else 400}">{e(text)}</span></div>')

def pill(text):
    ic = MALA if TEMA == "trabalho" else ""
    return (f'<span style="align-self:flex-start;display:flex;gap:12px;align-items:center;background:{ACC};color:{DARK};font-size:28px;font-weight:800;letter-spacing:2px;'
            f'text-transform:uppercase;padding:14px 26px;border-radius:999px">{ic}{e(text)}</span>')

def slide(s, i, n):
    k = s["kind"]
    if k == "cover":
        inner = (pill(s.get("kicker", "IA no dia a dia")) +
                 f'<h1 style="margin:0;font-size:{s.get("size",112)}px;line-height:1.04;font-weight:800;letter-spacing:-3px">{e(s["title"])}</h1>'
                 f'<p style="margin:0;font-size:44px;line-height:1.35;color:{MUTED}">{hl(s["sub"])}</p>')
        if TEMA == "trabalho":
            import personagens
            tabi = personagens.svg("tabi", ecra="check").replace("<svg ", '<svg width="300" height="380" ', 1)
            inner = (f'<div style="display:flex;gap:30px;align-items:flex-end"><div style="flex:1;display:flex;flex-direction:column;gap:40px">'
                     f'{inner}</div></div><div style="display:flex;justify-content:flex-end;margin-top:-40px">{tabi}</div>')
        return wrap(frame(inner, i, n, cover=True))
    if k == "prompt":
        inner = (f'<div style="display:flex;gap:28px;align-items:center"><span style="width:120px;height:120px;flex:none;border-radius:60px;background:{ACC};color:{DARK};'
                 f'display:flex;align-items:center;justify-content:center;font-size:52px;font-weight:800">{e(s["num"])}</span>'
                 f'<h1 style="margin:0;font-size:74px;line-height:1.06;font-weight:800;letter-spacing:-2px">{e(s["title"])}</h1></div>'
                 f'{prompt_box(s["prompt"])}'
                 f'<p style="margin:0;font-size:40px;line-height:1.4;color:{MUTED}">{e(s.get("body", ""))}</p>')
        return wrap(frame(inner, i, n))
    if k == "tip":
        boxes = ""
        if s.get("bad"): boxes += box("Evita", s["bad"], False) + box("Melhor", s["good"], True)
        if s.get("try"): boxes += box("Experimenta", s["try"], True)
        if s.get("chips"):
            boxes += '<div style="display:flex;flex-wrap:wrap;gap:18px">' + "".join(
                f'<span style="background:{CARD};border:2px solid {ACC};border-radius:999px;padding:18px 30px;font-size:30px;font-weight:600">{e(c)}</span>'
                for c in s["chips"]) + '</div>'
        bodysize = 38 if boxes else 46
        inner = (f'<span style="width:150px;height:150px;border-radius:75px;background:{ACC};color:{DARK};display:flex;align-items:center;'
                 f'justify-content:center;font-size:64px;font-weight:800">{e(s["num"])}</span>'
                 f'<h1 style="margin:0;font-size:84px;line-height:1.05;font-weight:800;letter-spacing:-2px">{e(s["title"])}</h1>'
                 f'<p style="margin:0;font-size:{bodysize}px;line-height:1.4;color:{MUTED}">{e(s["body"])}</p>'
                 f'<div style="display:flex;flex-direction:column;gap:20px">{boxes}</div>')
        return wrap(frame(inner, i, n))
    inner = (pill(s["kicker"]) +
             f'<h1 style="margin:0;font-size:88px;line-height:1.05;font-weight:800;letter-spacing:-2px">{e(s["title"])}</h1>'
             f'<p style="margin:0;font-size:40px;line-height:1.4;color:{MUTED}">{e(s["body"])}</p>'
             f'<div style="background:{ACC};color:{DARK};border-radius:32px;padding:40px 44px;display:flex;flex-direction:column;gap:16px">'
             f'<span style="font-size:44px;line-height:1.2;font-weight:800">{e(s["cta1"])}</span>'
             f'<span style="font-size:32px;font-weight:600">{e(s["cta2"])}</span></div>')
    return wrap(frame(inner, i, n))

import ilustracoes, personagens, carrossel_v3

def tabi_svg(w, ecra="grafico"):
    h = int(w * 380 / 300)
    s = personagens.svg("tabi", ecra=ecra).replace("<svg ", f'<svg width="{w}" height="{h}" ', 1)
    if TEMA == "alerta":  # contornos escuros: fundo claro por tras para o Tabi se ver
        s = (f'<div style="width:{w + 40}px;height:{w + 40}px;border-radius:50%;background:#F3F5FF;display:flex;align-items:flex-end;'
             f'justify-content:center;overflow:hidden">{s.replace(f"height=\"{h}\"", f"height=\"{int(h * 0.92)}\"", 1).replace(f"width=\"{w}\"", f"width=\"{int(w * 0.92)}\"", 1)}</div>')
    return s

def hl_claro(txt):
    """Destaque [..] dentro dos cartoes claros (chat, sms): azul, legivel em fundo claro."""
    return re.sub(r"\[(.+?)\]", lambda m: f'<b style="color:#2F5BFF">{m.group(1)}</b>', e(txt))

def visual(s):
    """Cartao ilustrado no topo dos slides tip (versao 2)."""
    card_bg = "#FFFFFF" if TEMA != "alerta" else "#F3F5FF"
    base = f'background:{card_bg};border:6px solid {DARK};border-radius:44px;height:520px;box-sizing:border-box;position:relative;display:flex;align-items:center;justify-content:center;padding:40px'
    tag = ""
    if s.get("etiqueta"):
        tag = (f'<span style="position:absolute;top:-30px;left:40px;background:{ACC};color:{DARK};border:5px solid {DARK};border-radius:999px;'
               f'padding:10px 26px;font-size:28px;font-weight:800;letter-spacing:1px;text-transform:uppercase">{e(s["etiqueta"])}</span>')
    if s.get("icone"):
        return f'<div style="{base}">{tag}{ilustracoes.svg(s["icone"], 400)}</div>'
    if s.get("chat"):
        bolhas = ""
        for quem, txt in s["chat"][:4]:
            eu = quem == "eu"
            bolhas += (f'<div style="align-self:{"flex-end" if eu else "flex-start"};max-width:78%;background:{"#2F5BFF" if eu else "#EEF1FB"};'
                       f'color:{"#FFFFFF" if eu else DARK};border-radius:30px;{"border-bottom-right-radius:8px" if eu else "border-bottom-left-radius:8px"};'
                       f'padding:20px 28px;font-size:31px;line-height:1.35">{hl_claro(txt) if not eu else hl(txt)}</div>')
        return (f'<div style="{base};flex-direction:column;align-items:stretch;justify-content:center;gap:18px">{tag}'
                f'<span style="font-size:24px;font-weight:800;letter-spacing:3px;color:#8A96C4;align-self:center">CONVERSA COM A IA</span>{bolhas}</div>')
    if s.get("sms"):
        m = s["sms"]
        return (f'<div style="{base};background:#E9EDFB">{tag}<div style="width:430px;height:470px;margin-top:70px;background:{DARK};border-radius:56px 56px 0 0;'
                f'padding:26px 22px 0;box-sizing:border-box"><div style="background:#FFFFFF;border-radius:36px 36px 0 0;height:100%;padding:26px 24px;'
                f'box-sizing:border-box;display:flex;flex-direction:column;gap:16px"><span style="text-align:center;font-size:24px;font-weight:800;color:{DARK}">{e(m["de"])}</span>'
                f'<div style="background:#EEF1FB;border-radius:26px;border-bottom-left-radius:8px;padding:18px 22px;font-size:27px;line-height:1.35;color:{DARK}">{hl_claro(m["texto"])}</div>'
                f'</div></div></div>')
    if s.get("comparar"):
        c = s["comparar"]
        col = lambda rot, txt, bom: (f'<div style="flex:1;background:{ACC if bom else "#FFE3E3"};border:5px solid {DARK};border-radius:32px;padding:28px;'
                                     f'display:flex;flex-direction:column;gap:14px"><span style="font-size:26px;font-weight:800;letter-spacing:2px;color:{DARK}">{rot}</span>'
                                     f'<span style="font-size:32px;line-height:1.35;color:{DARK};font-weight:600">{e(txt)}</span></div>')
        return f'<div style="{base};gap:24px;align-items:stretch">{tag}{col("✗ EVITA", c["mau"], False)}{col("✓ MELHOR", c["bom"], True)}</div>'
    return ""

def slide2(s, i, n):
    k = s["kind"]
    if k == "cover":
        bal = ""
        if s.get("tabi_diz"):
            bal = (f'<div style="background:{ACC};color:{DARK};border:6px solid {DARK};border-radius:40px;border-bottom-right-radius:8px;'
                   f'padding:26px 32px;font-size:36px;font-weight:800;line-height:1.25;max-width:470px;margin-bottom:200px">{e(s["tabi_diz"])}</div>')
        inner = (pill(s.get("kicker", "IA no dia a dia")) +
                 f'<h1 style="margin:0;font-size:{s.get("size", 126)}px;line-height:1.0;font-weight:800;letter-spacing:-4px">{e(s["title"])}</h1>'
                 f'<p style="margin:0;font-size:46px;line-height:1.3;color:{MUTED}">{hl(s["sub"])}</p>'
                 f'<div style="display:flex;justify-content:space-between;align-items:flex-end;margin-top:-10px">{bal}{tabi_svg(330, s.get("ecra", "onda"))}</div>')
        return wrap(frame(inner, i, n, cover=True))
    if k == "tip":
        extra = ""
        if s.get("try"): extra = box("Experimenta", s["try"], True)
        inner = (visual(s) +
                 f'<div style="display:flex;gap:28px;align-items:center"><span style="width:118px;height:118px;flex:none;border-radius:59px;background:{ACC};color:{DARK};'
                 f'display:flex;align-items:center;justify-content:center;font-size:50px;font-weight:800">{e(s["num"])}</span>'
                 f'<h1 style="margin:0;font-size:{s.get("size", 76)}px;line-height:1.04;font-weight:800;letter-spacing:-2px">{e(s["title"])}</h1></div>'
                 f'<p style="margin:0;font-size:42px;line-height:1.35;color:{MUTED}">{hl(s["body"])}</p>{extra}')
        return wrap(frame(inner, i, n))
    if k == "prompt":
        return slide(s, i, n)
    inner = (pill(s["kicker"]) +
             f'<h1 style="margin:0;font-size:92px;line-height:1.03;font-weight:800;letter-spacing:-3px">{e(s["title"])}</h1>'
             f'<p style="margin:0;font-size:42px;line-height:1.38;color:{MUTED}">{e(s["body"])}</p>'
             f'<div style="display:flex;gap:26px;align-items:flex-end"><div style="flex:1;background:{ACC};color:{DARK};border-radius:36px;padding:40px 44px;'
             f'display:flex;flex-direction:column;gap:16px"><span style="font-size:44px;line-height:1.15;font-weight:800">{e(s["cta1"])}</span>'
             f'<span style="font-size:31px;font-weight:600;line-height:1.3">{e(s["cta2"])}</span></div>{tabi_svg(230, "check")}</div>')
    return wrap(frame(inner, i, n))

def wrap(body):
    return "<!doctype html><html lang='pt-PT'><head><meta charset='utf-8'>" + CSS + "</head><body>" + body + "</body></html>"

async def main(path):
    spec = json.load(open(path)); d = os.path.dirname(os.path.abspath(path)); n = len(spec["slides"])
    usar_tema(spec.get("tema", "dia"))
    global VERSAO; VERSAO = spec.get("versao", 1)
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1080, "height": 1350})
        for i, s in enumerate(spec["slides"], 1):
            tmp = f"/tmp/carrossel_{i}.html"; open(tmp, "w").write(carrossel_v3.pagina(s, i, n, TEMA, FONTS) if VERSAO == 3 else slide2(s, i, n) if VERSAO == 2 else slide(s, i, n))
            await pg.goto("file://" + tmp); await pg.wait_for_timeout(250)
            h = await pg.evaluate("document.body.scrollHeight")
            if h > 1352: print(f"AVISO: slide {i} transborda ({h}px)")
            await pg.screenshot(path=os.path.join(d, f"carrossel-{i}.png"), clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
        await b.close()
    print(f"{n} slides em {d}")

if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
