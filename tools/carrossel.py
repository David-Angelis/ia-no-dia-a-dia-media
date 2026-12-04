"""Gera os slides PNG (1080x1350) de um carrossel a partir de um ficheiro JSON.

Uso: python3 tools/carrossel.py <pasta-do-dia>/carrossel.json
Escreve <pasta-do-dia>/carrossel-1.png ... carrossel-N.png

Formato do JSON:
{
  "slides": [
    {"kind": "cover", "kicker": "...", "title": "...", "sub": "texto com [destaque] entre parenteses retos"},
    {"kind": "tip", "num": "01", "title": "...", "body": "...",
     "bad": "...", "good": "...",          (opcional: par Evita / Melhor)
     "try": "...",                          (opcional: caixa Experimenta)
     "chips": ["...", "..."]},              (opcional)
    {"kind": "end", "kicker": "...", "title": "...", "body": "...", "cta1": "...", "cta2": "..."}
  ],
  "alts": ["texto alternativo de cada slide", ...],
  "caption": "legenda do post"
}
"""
import asyncio, html, json, os, re, sys
from playwright.async_api import async_playwright

HANDLE = "@ia.no.dia.a.dia"
BG = "#12163A"; CARD = "#1E2456"; ACC = "#FFD23F"; TXT = "#FFFFFF"; MUTED = "#C9CCE8"; BAD = "#FF8A80"
FD = "file:///usr/share/fonts/opentype/inter/"
CSS = f"""<style>
@font-face{{font-family:'Head';src:url('{FD}InterDisplay-Bold.otf');font-weight:700}}
@font-face{{font-family:'Body';src:url('{FD}Inter-Regular.otf');font-weight:400}}
@font-face{{font-family:'Body';src:url('{FD}Inter-Medium.otf');font-weight:500}}
@font-face{{font-family:'Body';src:url('{FD}Inter-SemiBold.otf');font-weight:600}}
body{{margin:0}}</style>"""
ARROW = (f'<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="{ACC}" stroke-width="2.2" '
         'stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"></path><path d="M13 6l6 6-6 6"></path></svg>')

e = html.escape
def hl(s):
    return re.sub(r"\[(.+?)\]", lambda m: f'<span style="color:{ACC};font-weight:600">{m.group(1)}</span>', e(s))

def frame(inner, i, n):
    top = (f'<div style="display:flex;justify-content:space-between;font-size:28px;font-weight:600;color:{MUTED}">'
           f'<span>{HANDLE}</span><span>{i} / {n}</span></div>')
    foot = "" if i == n else (f'<div style="display:flex;justify-content:flex-end;align-items:center;gap:12px;font-size:30px;'
                              f'font-weight:600;color:{ACC}"><span>Desliza</span>{ARROW}</div>')
    if i == n: foot = "<div></div>"
    return (f'<div style="width:1080px;height:1350px;box-sizing:border-box;padding:88px 96px;background:{BG};color:{TXT};'
            f'display:flex;flex-direction:column;justify-content:space-between;font-family:Body,sans-serif">'
            f'{top}<div style="display:flex;flex-direction:column;gap:40px">{inner}</div>{foot}</div>')

def box(label, text, yellow, labelcol=None):
    bg, col = (ACC, BG) if yellow else (CARD, TXT)
    lc = labelcol or col
    return (f'<div style="background:{bg};color:{col};border-radius:28px;padding:32px 36px;display:flex;flex-direction:column;gap:10px">'
            f'<span style="font-size:24px;font-weight:600;letter-spacing:2px;text-transform:uppercase;color:{lc}">{label}</span>'
            f'<span style="font-size:34px;line-height:1.35;font-weight:500">{e(text)}</span></div>')

def slide(s, i, n):
    k = s["kind"]
    if k == "cover":
        inner = (f'<span style="font-size:30px;font-weight:600;letter-spacing:4px;text-transform:uppercase;color:{ACC}">{e(s.get("kicker","IA no dia a dia"))}</span>'
                 f'<h1 style="margin:0;font-family:Head;font-size:{s.get("size",124)}px;line-height:1.02">{e(s["title"])}</h1>'
                 f'<p style="margin:0;font-size:46px;line-height:1.35;color:{MUTED}">{hl(s["sub"])}</p>')
    elif k == "tip":
        boxes = ""
        if s.get("bad"):
            boxes += box("Evita", s["bad"], False, BAD) + box("Melhor", s["good"], True)
        if s.get("try"):
            boxes += box("Experimenta", s["try"], True)
        if s.get("chips"):
            boxes += '<div style="display:flex;flex-wrap:wrap;gap:18px">' + "".join(
                f'<span style="background:{CARD};border:2px solid {ACC};border-radius:999px;padding:18px 30px;font-size:32px;font-weight:500">{e(c)}</span>'
                for c in s["chips"]) + '</div>'
        bodysize = 38 if boxes else 46
        inner = (f'<div style="font-family:Head;font-size:150px;line-height:1;color:{ACC}">{e(s["num"])}</div>'
                 f'<h1 style="margin:0;font-family:Head;font-size:84px;line-height:1.05">{e(s["title"])}</h1>'
                 f'<p style="margin:0;font-size:{bodysize}px;line-height:1.4;color:{MUTED}">{e(s["body"])}</p>'
                 f'<div style="display:flex;flex-direction:column;gap:20px">{boxes}</div>')
    else:
        inner = (f'<span style="font-size:30px;font-weight:600;letter-spacing:4px;text-transform:uppercase;color:{ACC}">{e(s["kicker"])}</span>'
                 f'<h1 style="margin:0;font-family:Head;font-size:92px;line-height:1.05">{e(s["title"])}</h1>'
                 f'<p style="margin:0;font-size:40px;line-height:1.4;color:{MUTED}">{e(s["body"])}</p>'
                 f'<div style="background:{ACC};color:{BG};border-radius:32px;padding:40px 44px;display:flex;flex-direction:column;gap:16px">'
                 f'<span style="font-family:Head;font-size:46px;line-height:1.15">{e(s["cta1"])}</span>'
                 f'<span style="font-size:34px;font-weight:500">{e(s["cta2"])}</span></div>')
    return "<!doctype html><html lang='pt-PT'><head><meta charset='utf-8'>" + CSS + "</head><body>" + frame(inner, i, n) + "</body></html>"

async def main(path):
    spec = json.load(open(path)); d = os.path.dirname(os.path.abspath(path)); n = len(spec["slides"])
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1080, "height": 1350})
        for i, s in enumerate(spec["slides"], 1):
            tmp = f"/tmp/carrossel_{i}.html"; open(tmp, "w").write(slide(s, i, n))
            await pg.goto("file://" + tmp); await pg.wait_for_timeout(250)
            h = await pg.evaluate("document.body.scrollHeight")
            if h > 1352: print(f"AVISO: slide {i} transborda ({h}px)")
            await pg.screenshot(path=os.path.join(d, f"carrossel-{i}.png"), clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
        await b.close()
    print(f"{n} slides em {d}")

if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
