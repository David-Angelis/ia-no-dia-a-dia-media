"""Carrossel versao 3: fundos em degrade, cartoes de vidro, ilustracoes em relevo (Fluent Emoji, licenca MIT).

Chamado por tools/carrossel.py quando o JSON tem "versao": 3. Campos:
  topo: "versao": 3, "tema": "dia" | "trabalho" | "alerta"
  cover: kicker, title (usa [palavra] para o destaque lima), sub, "ilustra": [emoji principal, emoji 2, emoji 3] (1 a 3),
         "tabi_diz": frase curta do Tabi, "ecra": ecra do Tabi
  tip:   num, title (com [destaque]), body, e UM visual no cartao:
         "emoji": nome (+ "etiqueta": texto curto no canto, + "legenda": frase curta em baixo)
         ou "chat": [["eu", "..."], ["ia", "..."]]  ou "sms": {"de": "...", "texto": "..."}
         ou "comparar": {"mau": "...", "bom": "..."}
  prompt (tema trabalho): num, title, prompt (com [campos]), body, "emoji" opcional
  end:   kicker, title (com [destaque]), body, cta1, cta2
Emojis disponiveis: tools/emoji.py (LISTA). Nomes no formato Fluent Emoji: "mobile-phone", "locked-with-key"...
"""
import html, re
import emoji, personagens

DARK = "#10204F"; ACC = "#D7FF3A"; BLUE = "#2F5BFF"; RED = "#FF4D6D"

TEMAS = {
    "dia": dict(bg="radial-gradient(900px 700px at 88% 6%,#7A5CFF 0%,transparent 60%),radial-gradient(800px 700px at 0% 100%,#00C2FF 0%,transparent 55%),linear-gradient(160deg,#2F5BFF,#1B2E9E)",
                txt="#FFFFFF", muted="#E3E9FF", pill_bg="rgba(255,255,255,.16)", pill_bd="rgba(255,255,255,.4)", pill_tx="#FFFFFF"),
    "trabalho": dict(bg="radial-gradient(800px 600px at 90% 0%,rgba(215,255,58,.55) 0%,transparent 60%),radial-gradient(800px 700px at 0% 100%,rgba(47,91,255,.25) 0%,transparent 60%),linear-gradient(170deg,#F7F4EC,#E8EDFF)",
                     txt=DARK, muted="#3A4A80", pill_bg="rgba(16,32,79,.06)", pill_bd="rgba(16,32,79,.25)", pill_tx=DARK),
    "alerta": dict(bg="radial-gradient(800px 650px at 92% 4%,rgba(255,77,109,.55) 0%,transparent 60%),radial-gradient(800px 700px at 0% 100%,rgba(122,92,255,.5) 0%,transparent 55%),linear-gradient(165deg,#1A2766,#0B1330)",
                   txt="#FFFFFF", muted="#D3DBFF", pill_bg="rgba(255,77,109,.22)", pill_bd="rgba(255,120,140,.6)", pill_tx="#FFFFFF"),
}


def e(s): return html.escape(str(s))


def mark(s):
    return re.sub(r"\[(.+?)\]", lambda m: f'<span class="mark">{m.group(1)}</span>', e(s))


def hl_azul(s):
    return re.sub(r"\[(.+?)\]", lambda m: f'<b style="color:{BLUE}">{m.group(1)}</b>', e(s))


def css(fonts, t):
    T = TEMAS[t]
    return f"""@font-face{{font-family:Sora;src:url('{fonts}Sora-400.ttf');font-weight:400}}
@font-face{{font-family:Sora;src:url('{fonts}Sora-600.ttf');font-weight:600}}
@font-face{{font-family:Sora;src:url('{fonts}Sora-800.ttf');font-weight:800}}
@font-face{{font-family:Mono;src:url('{fonts}DejaVuSansMono.ttf')}}
body{{margin:0;width:1080px;height:1350px;font-family:Sora;overflow:hidden;position:relative;color:{T['txt']}}}
.bg{{position:absolute;inset:0;background:{T['bg']}}}
.grain{{position:absolute;inset:0;opacity:.07;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='200' height='200'%3E%3Cfilter id='n'%3E%3CfeTurbulence baseFrequency='.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='200' height='200' filter='url(%23n)'/%3E%3C/svg%3E")}}
.top{{position:absolute;top:56px;left:72px;right:72px;display:flex;justify-content:space-between;font-size:28px;font-weight:600;opacity:.85}}
.pill{{display:inline-flex;align-items:center;gap:10px;background:{T['pill_bg']};border:2px solid {T['pill_bd']};color:{T['pill_tx']};font-weight:800;font-size:26px;letter-spacing:2px;text-transform:uppercase;padding:12px 26px;border-radius:999px}}
h1{{font-weight:800;letter-spacing:-3px;margin:0}}
.mark{{background:{ACC};color:{DARK};padding:0 16px;border-radius:22px;-webkit-box-decoration-break:clone;box-decoration-break:clone}}
.glass{{background:rgba(255,255,255,.92);border-radius:48px;box-shadow:0 40px 80px rgba(10,20,80,.30),inset 0 0 0 2px rgba(255,255,255,.7);color:{DARK}}}
.sh{{filter:drop-shadow(0 24px 28px rgba(10,20,80,.35))}}
.seta{{position:absolute;right:72px;bottom:72px;width:96px;height:96px;border-radius:50%;background:{ACC};display:flex;align-items:center;justify-content:center;font-size:46px;font-weight:800;color:{DARK};box-shadow:0 14px 30px rgba(10,20,80,.3)}}
.muted{{color:{T['muted']}}}"""


def tabi(w, ecra="grafico", halo=False):
    h = int(w * 380 / 300)
    s = personagens.svg("tabi", ecra=ecra).replace("<svg ", f'<svg width="{w}" height="{h}" ', 1)
    if halo:
        return (f'<div style="width:{w + 50}px;height:{w + 50}px;border-radius:50%;background:radial-gradient(circle,#FFFFFF 0%,#E7ECFF 70%);'
                f'display:flex;align-items:flex-end;justify-content:center;overflow:hidden;box-shadow:0 24px 50px rgba(10,20,80,.35)">'
                f'{s.replace(f"width=\"{w}\"", f"width=\"{int(w*.9)}\"", 1).replace(f"height=\"{h}\"", f"height=\"{int(h*.9)}\"", 1)}</div>')
    return f'<div class="sh">{s}</div>'


def tamanho_titulo(t, base):
    n = len(re.sub(r"[\[\]]", "", t))
    return base if n <= 16 else int(base * .86) if n <= 26 else int(base * .74) if n <= 38 else int(base * .64)


def visual(s, alt=620):
    if s.get("emoji"):
        tag = f'<span style="position:absolute;left:40px;top:40px;background:{ACC};color:{DARK};font-weight:800;font-size:28px;letter-spacing:2px;text-transform:uppercase;padding:12px 24px;border-radius:999px">{e(s["etiqueta"])}</span>' if s.get("etiqueta") else ""
        leg = f'<span style="position:absolute;left:40px;bottom:40px;max-width:80%;background:{DARK};color:#fff;font-weight:800;font-size:30px;line-height:1.25;padding:16px 26px;border-radius:24px">{e(s["legenda"])}</span>' if s.get("legenda") else ""
        return (f'<div class="glass" style="position:relative;height:{alt}px;overflow:hidden">'
                f'<div style="position:absolute;inset:0;background:radial-gradient(480px 380px at 50% 42%,#FFF1C2,transparent 70%)"></div>'
                f'<div class="sh" style="position:absolute;left:50%;top:{(alt - 380) // 2 - (40 if leg else 0)}px;transform:translateX(-50%)">{emoji.svg(s["emoji"], min(380, alt - 160))}</div>{tag}{leg}</div>')
    if s.get("chat"):
        b = ""
        for quem, txt in s["chat"][:4]:
            eu = quem == "eu"
            b += (f'<div style="align-self:{"flex-end" if eu else "flex-start"};max-width:80%;background:{BLUE if eu else "#EEF1FB"};color:{"#fff" if eu else DARK};'
                  f'border-radius:32px;{"border-bottom-right-radius:8px" if eu else "border-bottom-left-radius:8px"};padding:22px 30px;font-size:33px;line-height:1.35">'
                  f'{e(re.sub(r"[\[\]]", "", txt)) if eu else hl_azul(txt)}</div>')
        return (f'<div class="glass" style="height:620px;box-sizing:border-box;padding:44px;display:flex;flex-direction:column;justify-content:center;gap:20px">'
                f'<div style="display:flex;align-items:center;gap:14px;align-self:center;font-size:24px;font-weight:800;letter-spacing:3px;color:#8A96C4">{emoji.svg("robot", 44)} CONVERSA COM A IA</div>{b}</div>')
    if s.get("sms"):
        m = s["sms"]
        return (f'<div class="glass" style="height:620px;position:relative;overflow:hidden;display:flex;justify-content:center;align-items:flex-end;background:linear-gradient(180deg,#EEF2FF,#DCE4FF)">'
                f'<div style="width:470px;height:540px;background:{DARK};border-radius:60px 60px 0 0;padding:26px 24px 0;box-sizing:border-box;box-shadow:0 -10px 40px rgba(10,20,80,.25)">'
                f'<div style="background:#fff;border-radius:40px 40px 0 0;height:100%;padding:30px 26px;box-sizing:border-box;display:flex;flex-direction:column;gap:18px">'
                f'<div style="display:flex;align-items:center;gap:12px;justify-content:center;font-size:25px;font-weight:800;color:{DARK}">{emoji.svg("bust-in-silhouette", 40)}{e(m["de"])}</div>'
                f'<div style="background:#EEF1FB;border-radius:28px;border-bottom-left-radius:8px;padding:20px 24px;font-size:29px;line-height:1.38;color:{DARK}">{hl_azul(m["texto"])}</div>'
                f'</div></div><div class="sh" style="position:absolute;right:46px;top:40px">{emoji.svg("warning", 120)}</div></div>')
    if s.get("comparar"):
        c = s["comparar"]
        col = lambda ic, rot, txt, bom: (f'<div style="flex:1;background:{ACC if bom else "#FFE3E8"};border-radius:36px;padding:34px;display:flex;flex-direction:column;gap:18px">'
                                         f'<div style="display:flex;align-items:center;gap:12px;font-size:26px;font-weight:800;letter-spacing:2px;color:{DARK}">{emoji.svg(ic, 52)}{rot}</div>'
                                         f'<span style="font-size:34px;line-height:1.35;font-weight:600;color:{DARK}">{e(txt)}</span></div>')
        return (f'<div class="glass" style="height:620px;box-sizing:border-box;padding:40px;display:flex;gap:26px">'
                f'{col("cross-mark", "EVITA", c["mau"], False)}{col("check-mark-button", "MELHOR", c["bom"], True)}</div>')
    return ""


def cover(s, t):
    il = (s.get("ilustra") or ["sparkles"])[:3]
    comp = (f'<div class="glass" style="position:absolute;left:40px;top:50px;width:320px;height:320px;transform:rotate(-6deg);display:flex;align-items:center;justify-content:center">{emoji.svg(il[0], 230)}</div>')
    if len(il) > 1: comp += f'<div class="sh" style="position:absolute;right:-30px;bottom:-20px;transform:rotate(12deg)">{emoji.svg(il[1], 210)}</div>'
    if len(il) > 2: comp += f'<div class="sh" style="position:absolute;left:-20px;top:-20px">{emoji.svg(il[2], 130)}</div>'
    bal = (f'<div class="glass" style="padding:24px 30px;font-size:31px;font-weight:800;border-radius:36px 36px 36px 8px;margin-bottom:240px;max-width:290px">{e(s["tabi_diz"])}</div>' if s.get("tabi_diz") else "")
    tam = tamanho_titulo(s["title"], 140)
    return (f'<div style="position:absolute;top:150px;left:72px;right:72px"><span class="pill">{e(s.get("kicker", "IA no dia a dia"))}</span>'
            f'<h1 style="font-size:{tam}px;line-height:1.1;margin-top:40px">{mark(s["title"])}</h1>'
            f'<p class="muted" style="font-size:44px;line-height:1.3;margin:34px 0 0;max-width:680px">{e(re.sub(r"[\[\]]", "", s["sub"]))}</p></div>'
            f'<div class="sh" style="position:absolute;right:50px;bottom:140px"><div style="position:relative;width:420px;height:420px">{comp}</div></div>'
            f'<div style="position:absolute;left:56px;bottom:56px;display:flex;align-items:flex-end;gap:16px">{tabi(250, s.get("ecra", "onda"), halo=(t == "alerta"))}{bal}</div>'
            f'<div class="seta">→</div>')


def tip(s, t):
    extra = ""
    if s.get("try"):
        extra = (f'<div class="glass" style="margin-top:30px;padding:26px 32px;border-radius:32px;font-size:30px;line-height:1.35">'
                 f'<b style="font-size:22px;letter-spacing:2px;color:{BLUE}">EXPERIMENTA</b><br>{e(s["try"])}</div>')
    tam = tamanho_titulo(s["title"], 100)
    alt, topo = (480, 670) if s.get("try") else (620, 820)
    return (f'<div style="position:absolute;left:72px;right:72px;top:140px">{visual(s, alt)}</div>'
            f'<div style="position:absolute;left:72px;right:200px;top:{topo}px"><div style="display:flex;gap:24px;align-items:center">'
            f'<span style="flex:none;width:92px;height:92px;border-radius:50%;background:{ACC};color:{DARK};font-size:40px;font-weight:800;display:flex;align-items:center;justify-content:center">{e(s.get("num", ""))}</span>'
            f'<h1 style="font-size:{tam}px;line-height:1.05">{mark(s["title"])}</h1></div>'
            f'<p class="muted" style="font-size:40px;line-height:1.38;margin:26px 0 0;max-width:820px">{e(s["body"])}</p>{extra}</div>'
            f'<div class="seta">→</div>')


def prompt(s, t):
    p = re.sub(r"\[(.+?)\]", lambda m: f'<span style="color:{ACC}">[{m.group(1)}]</span>', e(s["prompt"]))
    ic = emoji.svg(s.get("emoji", "memo"), 120)
    return (f'<div style="position:absolute;left:72px;right:72px;top:150px;display:flex;flex-direction:column;gap:40px">'
            f'<div style="display:flex;gap:26px;align-items:center"><div class="sh">{ic}</div>'
            f'<h1 style="font-size:{tamanho_titulo(s["title"], 92)}px;line-height:1.05"><span style="color:{BLUE}">{e(s["num"])}.</span> {e(s["title"])}</h1></div>'
            f'<div style="background:{DARK};border-radius:40px;padding:40px 44px;box-shadow:0 30px 60px rgba(10,20,80,.3)">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px"><span style="font-size:24px;font-weight:800;letter-spacing:3px;color:{ACC}">COPIA ESTE PROMPT</span>{emoji.svg("clipboard", 52)}</div>'
            f'<div style="font-family:Mono,monospace;font-size:38px;line-height:1.45;color:#fff">{p}</div></div>'
            f'<p class="muted" style="font-size:40px;line-height:1.38;margin:0">{e(s.get("body", ""))}</p></div>'
            f'<div style="position:absolute;left:72px;bottom:70px;display:flex;align-items:flex-end;gap:20px">{tabi(200, "check")}'
            f'<div class="glass" style="padding:22px 28px;font-size:30px;font-weight:800;border-radius:32px 32px 32px 8px;margin-bottom:150px">Copia, cola e adapta!</div></div>'
            f'<div class="sh" style="position:absolute;right:190px;bottom:150px;transform:rotate(10deg)">{emoji.svg(s.get("emoji", "memo"), 230)}</div>'
            f'<div class="seta">→</div>')


def end(s, t):
    return (f'<div style="position:absolute;left:72px;right:72px;top:170px"><span class="pill">{e(s["kicker"])}</span>'
            f'<h1 style="font-size:{tamanho_titulo(s["title"], 112)}px;line-height:1.08;margin-top:40px">{mark(s["title"])}</h1>'
            f'<p class="muted" style="font-size:40px;line-height:1.4;margin:34px 0 0">{e(s["body"])}</p></div>'
            f'<div style="position:absolute;left:72px;right:72px;bottom:90px;display:flex;align-items:flex-end;gap:26px">'
            f'<div style="flex:1;background:{ACC};color:{DARK};border-radius:44px;padding:44px 46px;box-shadow:0 30px 60px rgba(10,20,80,.3)">'
            f'<div style="display:flex;gap:16px;align-items:center;font-size:46px;font-weight:800;line-height:1.15"><span style="flex:none;display:flex">{emoji.svg("pushpin", 64)}</span><span>{e(s["cta1"])}</span></div>'
            f'<div style="font-size:32px;font-weight:600;margin-top:18px;line-height:1.3">{e(s["cta2"])}</div></div>{tabi(230, "check", halo=(t == "alerta"))}</div>')


def pagina(s, i, n, t, fonts):
    k = s["kind"]
    corpo = {"cover": cover, "tip": tip, "prompt": prompt, "end": end}[k](s, t)
    return (f'<html><head><meta charset="utf-8"><style>{css(fonts, t)}</style></head><body><div class="bg"></div><div class="grain"></div>'
            f'<div class="top"><span>@ia.no.dia.a.dia</span><span>{i} / {n}</span></div>{corpo}</body></html>')
