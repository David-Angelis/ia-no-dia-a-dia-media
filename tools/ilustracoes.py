"""Ilustracoes SVG (estilo C) para os carrosseis versao 2.

svg(nome, tamanho=320) -> texto SVG. Nomes disponiveis: ver ICONES (ordem alfabetica em LISTA).
Componentes com texto (gerados em HTML pelo carrossel): chat, sms, comparar (ver tools/carrossel.py).
"""
B = "#2F5BFF"; L = "#D7FF3A"; D = "#10204F"; W = "#FFFFFF"; R = "#FF5A5A"; P = "#F2C9A5"; G = "#CFD7F5"
S = f'stroke="{D}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"'


def _x(cx, cy, r=18):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r + 8}" fill="{R}" {S}/>'
            f'<path d="M{cx - r / 2} {cy - r / 2} L{cx + r / 2} {cy + r / 2} M{cx + r / 2} {cy - r / 2} L{cx - r / 2} {cy + r / 2}" stroke="{W}" stroke-width="7" stroke-linecap="round"/>')


def _ok(cx, cy, r=18):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r + 8}" fill="{L}" {S}/>'
            f'<path d="M{cx - r / 2} {cy} L{cx - 2} {cy + r / 2} L{cx + r / 1.6} {cy - r / 2}" stroke="{D}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


ICONES = {
    # mao com seis dedos, o dedo a mais assinalado
    "mao": f'''<rect x="52" y="96" width="96" height="78" rx="26" fill="{P}" {S}/>
{''.join(f'<rect x="{56 + i * 15}" y="{42 + (abs(i - 2.5) * 7)}" width="13" height="{66 - abs(i - 2.5) * 6}" rx="6.5" fill="{P}" {S}/>' for i in range(6))}
<rect x="28" y="112" width="34" height="16" rx="8" fill="{P}" {S} transform="rotate(-30 45 120)"/>
<circle cx="139" cy="60" r="24" fill="none" stroke="{R}" stroke-width="7" stroke-dasharray="8 8"/>{_x(168, 34, 14)}''',
    # placa com letras deformadas
    "texto": f'''<rect x="92" y="120" width="16" height="64" fill="{G}" {S}/>
<rect x="24" y="40" width="152" height="86" rx="14" fill="{W}" {S}/>
<text x="100" y="98" font-family="Mono, monospace" font-size="38" font-weight="700" fill="{D}" text-anchor="middle">CΛFÉ</text>
<path d="M44 108 q12 -8 24 0 t24 0 t24 0 t24 0" fill="none" stroke="{R}" stroke-width="6" stroke-linecap="round"/>{_x(170, 40, 14)}''',
    # paisagem com linhas que nao batem certo
    "fundo": f'''<rect x="22" y="36" width="156" height="128" rx="16" fill="{W}" {S}/>
<path d="M30 140 L74 88 L102 120 L128 92 L170 140 Z" fill="{G}" {S}/>
<circle cx="146" cy="66" r="14" fill="{L}" {S}/>
<path d="M30 150 q20 -10 40 0 q20 12 40 -2 q22 -14 40 4 q12 8 20 2" fill="none" stroke="{R}" stroke-width="6" stroke-linecap="round"/>
<text x="62" y="76" font-family="Sora" font-size="44" font-weight="800" fill="{R}">?</text>''',
    # rosto liso e brilhante demais
    "pele": f'''<circle cx="100" cy="104" r="62" fill="{P}" {S}/>
<circle cx="78" cy="98" r="7" fill="{D}"/><circle cx="122" cy="98" r="7" fill="{D}"/>
<path d="M80 128 Q100 142 120 128" fill="none" {S}/>
{''.join(f'<path d="M{x} {y - 12} L{x + 4} {y - 4} L{x + 12} {y} L{x + 4} {y + 4} L{x} {y + 12} L{x - 4} {y + 4} L{x - 12} {y} L{x - 4} {y - 4} Z" fill="{L}" stroke="{D}" stroke-width="4" stroke-linejoin="round"/>' for x, y in ((150, 50), (46, 60), (160, 140)))}''',
    # sol e duas sombras em direcoes opostas
    "sombra": f'''<circle cx="44" cy="46" r="20" fill="{L}" {S}/>
<path d="M30 172 H178" {S}/>
<rect x="64" y="100" width="28" height="72" rx="6" fill="{B}" {S}/><path d="M92 172 L150 172 L118 150 Z" fill="{D}" opacity=".35"/>
<rect x="126" y="112" width="26" height="60" rx="6" fill="{B}" {S}/><path d="M126 172 L70 172 L104 156 Z" fill="{D}" opacity=".35"/>{_x(168, 64, 14)}''',
    # lupa sobre uma fotografia
    "lupa": f'''<rect x="22" y="44" width="120" height="96" rx="12" fill="{W}" {S}/>
<path d="M30 130 L64 92 L86 114 L104 96 L134 130 Z" fill="{G}" {S}/>
<circle cx="132" cy="118" r="38" fill="{L}" fill-opacity=".55" {S}/><path d="M160 146 L184 170" stroke="{D}" stroke-width="14" stroke-linecap="round"/>''',
    "alerta": f'''<path d="M100 26 L182 170 H18 Z" fill="{L}" {S}/><rect x="92" y="70" width="16" height="56" rx="8" fill="{D}"/><circle cx="100" cy="146" r="10" fill="{D}"/>''',
    "check": _ok(100, 100, 60),
    "proibido": _x(100, 100, 60),
    "telefone": f'''<rect x="62" y="20" width="76" height="160" rx="16" fill="{D}" {S}/><rect x="72" y="38" width="56" height="116" rx="6" fill="{B}"/>
<circle cx="100" cy="166" r="6" fill="{W}"/><path d="M148 60 q14 18 0 36 M160 48 q24 30 0 60" fill="none" stroke="{D}" stroke-width="7" stroke-linecap="round"/>''',
    "email": f'''<rect x="24" y="52" width="152" height="104" rx="12" fill="{W}" {S}/><path d="M28 58 L100 112 L172 58" fill="none" {S}/>''',
    "cadeado": f'''<path d="M66 92 V66 a34 34 0 0 1 68 0 V92" fill="none" stroke="{D}" stroke-width="12"/>
<rect x="44" y="90" width="112" height="86" rx="16" fill="{L}" {S}/><circle cx="100" cy="126" r="12" fill="{D}"/><rect x="95" y="130" width="10" height="26" rx="5" fill="{D}"/>''',
    "escudo": f'''<path d="M100 22 L168 46 V100 C168 142 136 168 100 180 C64 168 32 142 32 100 V46 Z" fill="{B}" {S}/>
<path d="M70 102 L92 124 L132 80" fill="none" stroke="{L}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>''',
    "lampada": f'''<path d="M100 26 a52 52 0 0 1 30 94 V140 H70 V120 a52 52 0 0 1 30 -94 Z" fill="{L}" {S}/>
<rect x="72" y="144" width="56" height="14" rx="5" fill="{G}" {S}/><rect x="80" y="162" width="40" height="14" rx="5" fill="{G}" {S}/>''',
    "olho": f'''<path d="M18 100 Q100 24 182 100 Q100 176 18 100 Z" fill="{W}" {S}/><circle cx="100" cy="100" r="34" fill="{B}" {S}/><circle cx="100" cy="100" r="13" fill="{D}"/>''',
    "video": f'''<rect x="20" y="50" width="160" height="100" rx="16" fill="{D}" {S}/><path d="M86 78 L124 100 L86 122 Z" fill="{L}"/>''',
    "voz": f'''<rect x="76" y="24" width="48" height="96" rx="24" fill="{L}" {S}/><path d="M52 96 a48 48 0 0 0 96 0" fill="none" {S}/><path d="M100 144 V176 M76 176 H124" {S}/>''',
    "chat": f'''<path d="M24 40 H140 a14 14 0 0 1 14 14 V104 a14 14 0 0 1 -14 14 H70 L44 140 V118 H24 a14 14 0 0 1 -14 -14 V54 a14 14 0 0 1 14 -14 Z" fill="{W}" {S}/>
<path d="M88 96 H176 a12 12 0 0 1 12 12 V150 a12 12 0 0 1 -12 12 H170 V180 L150 162 H88 a12 12 0 0 1 -12 -12 V108 a12 12 0 0 1 12 -12 Z" fill="{L}" {S}/>''',
    "dinheiro": f'''<rect x="20" y="58" width="160" height="88" rx="12" fill="{L}" {S}/><circle cx="100" cy="102" r="26" fill="{W}" {S}/>
<text x="100" y="114" font-family="Sora" font-size="34" font-weight="800" fill="{D}" text-anchor="middle">€</text>''',
    "calendario": f'''<rect x="28" y="40" width="144" height="136" rx="16" fill="{W}" {S}/><rect x="28" y="40" width="144" height="38" rx="16" fill="{B}" {S}/>
{''.join(f'<rect x="{48 + c * 38}" y="{92 + r * 26}" width="24" height="16" rx="4" fill="{L if (r, c) == (1, 2) else G}"/>' for r in range(3) for c in range(3))}''',
    "relogio": f'''<circle cx="100" cy="100" r="74" fill="{W}" {S}/><path d="M100 54 V100 L132 120" fill="none" stroke="{D}" stroke-width="10" stroke-linecap="round"/>''',
    "familia": f'''<circle cx="66" cy="66" r="24" fill="{P}" {S}/><path d="M26 170 q0 -60 40 -64 q40 4 40 64 Z" fill="{B}" {S}/>
<circle cx="138" cy="86" r="20" fill="{P}" {S}/><path d="M104 170 q0 -50 34 -54 q34 4 34 54 Z" fill="{L}" {S}/>''',
    "documento": f'''<path d="M46 22 H124 L156 54 V178 H46 Z" fill="{W}" {S}/><path d="M124 22 V54 H156" fill="none" {S}/>
{''.join(f'<path d="M66 {84 + k * 22} H{136 - (k % 2) * 24}" stroke="{G}" stroke-width="10" stroke-linecap="round"/>' for k in range(4))}''',
    "grafico": f'''<path d="M26 172 H178 M26 172 V28" {S} fill="none"/><rect x="44" y="118" width="26" height="54" fill="{G}" {S}/>
<rect x="86" y="88" width="26" height="84" fill="{B}" {S}/><rect x="128" y="52" width="26" height="120" fill="{L}" {S}/>''',
}
LISTA = sorted(ICONES)


def svg(nome, tamanho=320):
    return f'<svg width="{tamanho}" height="{tamanho}" viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">{ICONES[nome]}</svg>'
