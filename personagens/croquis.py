from playwright.sync_api import sync_playwright
import pathlib
B="#2F5BFF";L="#D7FF3A";D="#10204F";W="#FFFFFF"
def robotA():  # tête-écran carrée
    return f'''<svg viewBox="0 0 300 380"><line x1="150" y1="40" x2="150" y2="80" stroke="{D}" stroke-width="8"/><circle cx="150" cy="34" r="14" fill="{L}" stroke="{D}" stroke-width="6"/>
<rect x="55" y="78" width="190" height="150" rx="38" fill="{B}" stroke="{D}" stroke-width="8"/><rect x="78" y="100" width="144" height="100" rx="24" fill="{D}"/>
<ellipse cx="122" cy="140" rx="13" ry="18" fill="{L}"/><ellipse cx="178" cy="140" rx="13" ry="18" fill="{L}"/><path d="M128 172 Q150 188 172 172" stroke="{L}" stroke-width="7" fill="none" stroke-linecap="round"/>
<rect x="40" y="140" width="18" height="40" rx="9" fill="{L}" stroke="{D}" stroke-width="6"/><rect x="242" y="140" width="18" height="40" rx="9" fill="{L}" stroke="{D}" stroke-width="6"/>
<rect x="95" y="236" width="110" height="95" rx="26" fill="{W}" stroke="{D}" stroke-width="8"/><circle cx="150" cy="278" r="16" fill="{L}" stroke="{D}" stroke-width="6"/>
<path d="M95 262 Q60 280 66 318" stroke="{D}" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M205 262 Q244 250 252 214" stroke="{D}" stroke-width="12" fill="none" stroke-linecap="round"/><circle cx="252" cy="208" r="13" fill="{W}" stroke="{D}" stroke-width="6"/><circle cx="66" cy="322" r="13" fill="{W}" stroke="{D}" stroke-width="6"/>
<rect x="110" y="330" width="24" height="34" rx="10" fill="{D}"/><rect x="166" y="330" width="24" height="34" rx="10" fill="{D}"/></svg>'''
def robotB():  # boule flottante, un grand œil
    return f'''<svg viewBox="0 0 300 380"><ellipse cx="150" cy="352" rx="70" ry="12" fill="{D}" opacity=".18"/>
<circle cx="150" cy="185" r="115" fill="{W}" stroke="{D}" stroke-width="8"/><path d="M45 160 Q150 120 255 160 L255 175 Q150 140 45 175Z" fill="{B}"/>
<rect x="85" y="150" width="130" height="80" rx="40" fill="{D}"/><circle cx="150" cy="190" r="26" fill="{L}"/><circle cx="160" cy="180" r="8" fill="{W}"/>
<path d="M125 255 Q150 270 175 255" stroke="{D}" stroke-width="7" fill="none" stroke-linecap="round"/>
<path d="M150 70 L150 40" stroke="{D}" stroke-width="7"/><path d="M135 40 L165 40 L150 20Z" fill="{L}" stroke="{D}" stroke-width="5" stroke-linejoin="round"/>
<ellipse cx="30" cy="210" rx="20" ry="30" fill="{B}" stroke="{D}" stroke-width="7"/><ellipse cx="270" cy="200" rx="20" ry="30" fill="{B}" stroke="{D}" stroke-width="7" transform="rotate(-25 270 200)"/></svg>'''
def robotC():  # grand, sur roue, tablette
    return f'''<svg viewBox="0 0 300 380"><rect x="80" y="40" width="140" height="110" rx="20" fill="{L}" stroke="{D}" stroke-width="8"/>
<rect x="100" y="62" width="100" height="62" rx="14" fill="{W}" stroke="{D}" stroke-width="6"/><rect x="118" y="80" width="18" height="22" rx="6" fill="{D}"/><rect x="164" y="80" width="18" height="22" rx="6" fill="{D}"/><rect x="134" y="110" width="32" height="6" rx="3" fill="{B}"/>
<rect x="138" y="150" width="24" height="18" fill="{D}"/><rect x="85" y="166" width="130" height="140" rx="22" fill="{B}" stroke="{D}" stroke-width="8"/>
<rect x="108" y="190" width="84" height="56" rx="10" fill="{D}"/><path d="M118 230 L138 212 L155 224 L180 200" stroke="{L}" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M85 200 L50 250" stroke="{D}" stroke-width="12" stroke-linecap="round"/><path d="M215 200 L250 160" stroke="{D}" stroke-width="12" stroke-linecap="round"/><circle cx="50" cy="256" r="13" fill="{L}" stroke="{D}" stroke-width="6"/><circle cx="252" cy="154" r="13" fill="{L}" stroke="{D}" stroke-width="6"/>
<rect x="140" y="306" width="20" height="22" fill="{D}"/><circle cx="150" cy="345" r="26" fill="{D}"/><circle cx="150" cy="345" r="10" fill="{L}"/></svg>'''
def pessoa(pele, cabelo, roupa, extra="", cab=""):
    return f'''<svg viewBox="0 0 240 340"><path d="M40 340 Q40 220 120 215 Q200 220 200 340Z" fill="{roupa}" stroke="{D}" stroke-width="7"/>
<rect x="105" y="185" width="30" height="36" fill="{pele}" stroke="{D}" stroke-width="6"/>{cab}
<circle cx="120" cy="130" r="62" fill="{pele}" stroke="{D}" stroke-width="7"/>{cabelo}
<circle cx="98" cy="135" r="7" fill="{D}"/><circle cx="142" cy="135" r="7" fill="{D}"/><path d="M104 160 Q120 172 136 160" stroke="{D}" stroke-width="6" fill="none" stroke-linecap="round"/>{extra}</svg>'''
avo=pessoa("#F2C9A5",f'<path d="M58 125 Q60 62 120 62 Q180 62 182 125 Q170 90 120 88 Q70 90 58 125Z" fill="#CFCFD8" stroke="{D}" stroke-width="6"/><circle cx="120" cy="56" r="22" fill="#CFCFD8" stroke="{D}" stroke-width="6"/>',"#B85C7A",
  f'<circle cx="98" cy="135" r="17" fill="none" stroke="{D}" stroke-width="5"/><circle cx="142" cy="135" r="17" fill="none" stroke="{D}" stroke-width="5"/><line x1="115" y1="135" x2="125" y2="135" stroke="{D}" stroke-width="5"/><circle cx="120" cy="260" r="7" fill="{W}"/><circle cx="120" cy="290" r="7" fill="{W}"/>')
ado=pessoa("#C68B5E",f'<path d="M56 128 Q50 60 118 58 Q190 56 184 120 Q160 95 140 100 Q130 80 100 96 Q80 92 56 128Z" fill="#2B1B12" stroke="{D}" stroke-width="6"/>',L,
  f'<rect x="150" y="250" width="40" height="66" rx="8" fill="{D}"/><rect x="156" y="258" width="28" height="44" rx="4" fill="{B}"/><path d="M80 225 L95 270 M160 225 L145 270" stroke="{D}" stroke-width="5"/>')
mae=pessoa("#E8B48C",f'<path d="M54 140 Q48 62 120 60 Q192 62 186 140 L196 210 Q170 200 176 150 Q160 100 120 98 Q80 100 64 150 Q70 200 44 210Z" fill="#7A3B1E" stroke="{D}" stroke-width="6"/>',B,
  f'<path d="M95 222 L120 250 L145 222" fill="{W}" stroke="{D}" stroke-width="5"/>')
burlao=pessoa("#D9A07A",f'<path d="M50 150 Q40 50 120 46 Q200 50 190 150 Q180 90 120 86 Q60 90 50 150Z" fill="#3A3A48" stroke="{D}" stroke-width="6"/>',"#3A3A48",
  f'<rect x="78" y="122" width="36" height="22" rx="8" fill="{D}"/><rect x="126" y="122" width="36" height="22" rx="8" fill="{D}"/><line x1="114" y1="130" x2="126" y2="130" stroke="{D}" stroke-width="5"/><path d="M104 165 Q122 158 138 168" stroke="{W}" stroke-width="0" /><path d="M104 162 Q124 156 140 166" stroke="{D}" stroke-width="6" fill="none" stroke-linecap="round"/><circle cx="170" cy="275" r="20" fill="{L}" stroke="{D}" stroke-width="5"/><text x="170" y="283" font-size="22" font-family="Sora" font-weight="800" text-anchor="middle" fill="{D}">€</text>')
def card(svg,t,s,lab=""):
    return f'<div class="c">'+(f'<div class="lab">{lab}</div>' if lab else "")+f'{svg}<div class="t">{t}</div><div class="s">{s}</div></div>'
F=pathlib.Path("../tools/fonts").resolve()
html=f'''<html><head><style>
@font-face{{font-family:Sora;src:url(file://{F}/Sora-400.ttf);font-weight:400}}@font-face{{font-family:Sora;src:url(file://{F}/Sora-600.ttf);font-weight:600}}@font-face{{font-family:Sora;src:url(file://{F}/Sora-800.ttf);font-weight:800}}
body{{margin:0;width:1080px;height:1320px;background:#F3F5FF;font-family:Sora;color:{D}}}
h1{{font-size:54px;font-weight:800;margin:56px 60px 6px}} h2{{font-size:30px;font-weight:800;margin:40px 60px 16px;color:{B}}} p{{margin:0 60px;font-size:24px}}
.row{{display:flex;gap:18px;margin:0 40px}} .c{{flex:1;background:#fff;border-radius:28px;padding:18px 10px 22px;text-align:center;border:4px solid {D};position:relative}}
.c svg{{width:100%;height:auto}} .t{{font-weight:800;font-size:28px;margin-top:6px}} .s{{font-size:19px;opacity:.75;margin-top:4px;padding:0 6px}}
.lab{{position:absolute;top:14px;left:14px;background:{L};border:3px solid {D};border-radius:40px;font-weight:800;font-size:26px;width:46px;height:46px;line-height:46px}}
.h .t{{font-size:24px}} .h .s{{font-size:17px}}
</style></head><body>
<h1>O elenco · croquis</h1><p>Escolhe o robô (A, B ou C). As pessoas mudam conforme o tema.</p>
<h2>O robô que explica</h2>
<div class="row">{card(robotA(),"Bit","Cabeça-ecrã, simpático, expressivo","A")}{card(robotB(),"Pixel","Bola flutuante, um olho grande","B")}{card(robotC(),"Tabi","Alto, sobre roda, mostra gráficos","C")}</div>
<h2>Com quem fala</h2>
<div class="row h">{card(avo,"Avó Rosa","Burlas, telemóvel, WhatsApp")}{card(ado,"Tiago, 16","Escola, redes, deepfakes")}{card(mae,"Ana","Trabalho, ChatGPT, dia a dia")}{card(burlao,"O burlão","Só nas Alertas Burla")}</div>
</body></html>'''
pathlib.Path("croquis.html").write_text(html)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={"width":1080,"height":1320});pg.goto("file://"+str(pathlib.Path("croquis.html").resolve()));pg.wait_for_timeout(500);pg.screenshot(path="croquis.png");b.close()
