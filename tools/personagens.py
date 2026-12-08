"""Personagens da serie animada (estilo C), desenhados em SVG com variantes para animar.

svg(nome, boca=0|1|2, olhos=True|False, ecra="grafico", telefone=False) -> texto SVG
Personagens: tabi (robo), rosa (avo), tiago, ana, burlao.
"""
B = "#2F5BFF"; L = "#D7FF3A"; D = "#10204F"; W = "#FFFFFF"; R = "#FF5A5A"

TAMANHO = {"tabi": (300, 380), "rosa": (240, 340), "tiago": (240, 340), "ana": (240, 340), "burlao": (240, 340)}


def _ecra(tipo):
    if tipo == "onda":
        xs = [118, 128, 138, 148, 158, 168, 178, 188]; hs = [8, 18, 26, 14, 24, 30, 16, 8]
        return "".join(f'<rect x="{x-3}" y="{218-h}" width="6" height="{2*h}" rx="3" fill="{L}"/>' for x, h in zip(xs, hs))
    if tipo == "telefone":
        return (f'<rect x="138" y="196" width="24" height="42" rx="5" fill="none" stroke="{L}" stroke-width="5"/>'
                f'<path d="M168 204 Q178 217 168 230" stroke="{L}" stroke-width="4" fill="none" stroke-linecap="round"/>'
                f'<path d="M176 198 Q190 217 176 236" stroke="{L}" stroke-width="4" fill="none" stroke-linecap="round"/>')
    if tipo == "check":
        return f'<path d="M128 218 L144 234 L174 200" stroke="{L}" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    if tipo == "alerta":
        return (f'<path d="M150 196 L176 240 L124 240Z" fill="none" stroke="{R}" stroke-width="6" stroke-linejoin="round"/>'
                f'<rect x="147" y="210" width="6" height="16" rx="3" fill="{R}"/><circle cx="150" cy="233" r="3.5" fill="{R}"/>')
    return f'<path d="M118 230 L138 212 L155 224 L180 200" stroke="{L}" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'


def _ecra_redondo(tipo):
    """Icone no ecra redondo da barriga do Tabi (centro 150,222, raio 34)."""
    if tipo == "onda":
        xs = [128, 136, 144, 152, 160, 168]; hs = [6, 14, 20, 12, 18, 8]
        return "".join(f'<rect x="{x-3}" y="{222-h}" width="6" height="{2*h}" rx="3" fill="{L}"/>' for x, h in zip(xs, hs))
    if tipo == "telefone":
        return (f'<rect x="138" y="206" width="20" height="34" rx="4" fill="none" stroke="{L}" stroke-width="5"/>'
                f'<path d="M163 212 Q170 222 163 232" stroke="{L}" stroke-width="4" fill="none" stroke-linecap="round"/>')
    if tipo == "check":
        return f'<path d="M134 224 L146 236 L168 210" stroke="{L}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    if tipo == "alerta":
        return (f'<path d="M150 202 L170 238 L130 238Z" fill="none" stroke="{R}" stroke-width="5" stroke-linejoin="round"/>'
                f'<rect x="147.5" y="214" width="5" height="12" rx="2.5" fill="{R}"/><circle cx="150" cy="232" r="3" fill="{R}"/>')
    return f'<path d="M130 232 L142 218 L154 226 L170 208" stroke="{L}" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'


def tabi(boca=0, olhos=True, ecra="grafico", **_):
    """Tabi (versao B): antena, cabeca lima, corpo redondo azul com ecra redondo, pernas."""
    if olhos:
        o = f'<ellipse cx="127" cy="91" rx="9" ry="12" fill="{D}"/><ellipse cx="173" cy="91" rx="9" ry="12" fill="{D}"/>'
    else:
        o = f'<path d="M117 93 Q127 98 137 93 M163 93 Q173 98 183 93" stroke="{D}" stroke-width="5" fill="none" stroke-linecap="round"/>'
    if boca == 0:
        m = f'<path d="M136 111 Q150 120 164 111" stroke="{B}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    else:
        ry = [0, 6, 10][boca]
        m = f'<ellipse cx="150" cy="{113 + ry / 3}" rx="{10 + 3 * boca}" ry="{ry}" fill="{B}"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 380">
<line x1="150" y1="18" x2="150" y2="44" stroke="{D}" stroke-width="7"/><circle cx="150" cy="14" r="11" fill="{L}" stroke="{D}" stroke-width="6"/>
<rect x="78" y="40" width="144" height="112" rx="48" fill="{L}" stroke="{D}" stroke-width="8"/>
<rect x="100" y="64" width="100" height="62" rx="26" fill="{W}" stroke="{D}" stroke-width="6"/>{o}{m}
<path d="M94 200 Q58 214 56 252" stroke="{D}" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M206 196 Q244 184 250 150" stroke="{D}" stroke-width="12" fill="none" stroke-linecap="round"/>
<circle cx="56" cy="258" r="13" fill="{L}" stroke="{D}" stroke-width="6"/><circle cx="252" cy="144" r="13" fill="{L}" stroke="{D}" stroke-width="6"/>
<rect x="116" y="282" width="22" height="50" rx="10" fill="{D}"/><rect x="162" y="282" width="22" height="50" rx="10" fill="{D}"/>
<rect x="92" y="158" width="116" height="128" rx="56" fill="{B}" stroke="{D}" stroke-width="8"/>
<circle cx="150" cy="222" r="34" fill="{D}"/>{_ecra_redondo(ecra)}
<rect x="100" y="326" width="44" height="22" rx="11" fill="{L}" stroke="{D}" stroke-width="6"/><rect x="156" y="326" width="44" height="22" rx="11" fill="{L}" stroke="{D}" stroke-width="6"/></svg>'''


def _boca_pessoa(boca):
    if boca == 0:
        return f'<path d="M104 160 Q120 172 136 160" stroke="{D}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    ry = [0, 6, 11][boca]
    return f'<ellipse cx="120" cy="{163 + ry/3}" rx="{11 + 2*boca}" ry="{ry}" fill="{D}"/><ellipse cx="120" cy="{163 + ry/3 + ry*0.45}" rx="{6 + boca}" ry="{ry*0.35}" fill="#E0566F"/>'


def _olhos_pessoa(olhos):
    if olhos:
        return f'<circle cx="98" cy="135" r="7" fill="{D}"/><circle cx="142" cy="135" r="7" fill="{D}"/>'
    return f'<path d="M90 136 Q98 141 106 136 M134 136 Q142 141 150 136" stroke="{D}" stroke-width="5" fill="none" stroke-linecap="round"/>'


def _telefone():
    return f'<rect x="168" y="112" width="26" height="50" rx="7" fill="{D}" transform="rotate(14 181 137)"/><rect x="173" y="120" width="16" height="32" rx="3" fill="{B}" transform="rotate(14 181 137)"/>'


def _pessoa(pele, cabelo, roupa, frente="", rosto="", boca=0, olhos=True, telefone=False, oculos_escuros=False, **_):
    oc = "" if oculos_escuros else _olhos_pessoa(olhos)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 340"><path d="M40 340 Q40 220 120 215 Q200 220 200 340Z" fill="{roupa}" stroke="{D}" stroke-width="7"/>
<rect x="105" y="185" width="30" height="36" fill="{pele}" stroke="{D}" stroke-width="6"/>
<circle cx="120" cy="130" r="62" fill="{pele}" stroke="{D}" stroke-width="7"/>{cabelo}{oc}{rosto}{_boca_pessoa(boca)}{frente}{_telefone() if telefone else ""}</svg>'''


def rosa(**k):
    cab = (f'<path d="M58 125 Q60 62 120 62 Q180 62 182 125 Q170 90 120 88 Q70 90 58 125Z" fill="#CFCFD8" stroke="{D}" stroke-width="6"/>'
           f'<circle cx="120" cy="56" r="22" fill="#CFCFD8" stroke="{D}" stroke-width="6"/>')
    rosto = (f'<circle cx="98" cy="135" r="17" fill="none" stroke="{D}" stroke-width="5"/><circle cx="142" cy="135" r="17" fill="none" stroke="{D}" stroke-width="5"/>'
             f'<line x1="115" y1="135" x2="125" y2="135" stroke="{D}" stroke-width="5"/>')
    frente = f'<circle cx="120" cy="260" r="7" fill="{W}"/><circle cx="120" cy="290" r="7" fill="{W}"/>'
    return _pessoa("#F2C9A5", cab, "#B85C7A", frente, rosto, **k)


def tiago(**k):
    cab = f'<path d="M56 128 Q50 60 118 58 Q190 56 184 120 Q160 95 140 100 Q130 80 100 96 Q80 92 56 128Z" fill="#2B1B12" stroke="{D}" stroke-width="6"/>'
    frente = (f'<rect x="150" y="250" width="40" height="66" rx="8" fill="{D}"/><rect x="156" y="258" width="28" height="44" rx="4" fill="{B}"/>'
              f'<path d="M80 225 L95 270 M160 225 L145 270" stroke="{D}" stroke-width="5"/>')
    return _pessoa("#C68B5E", cab, L, frente, "", **k)


def ana(**k):
    cab = f'<path d="M54 140 Q48 62 120 60 Q192 62 186 140 L196 210 Q170 200 176 150 Q160 100 120 98 Q80 100 64 150 Q70 200 44 210Z" fill="#7A3B1E" stroke="{D}" stroke-width="6"/>'
    frente = f'<path d="M95 222 L120 250 L145 222" fill="{W}" stroke="{D}" stroke-width="5"/>'
    return _pessoa("#E8B48C", cab, B, frente, "", **k)


def burlao(**k):
    cab = f'<path d="M50 150 Q40 50 120 46 Q200 50 190 150 Q180 90 120 86 Q60 90 50 150Z" fill="#3A3A48" stroke="{D}" stroke-width="6"/>'
    rosto = (f'<rect x="78" y="122" width="36" height="22" rx="8" fill="{D}"/><rect x="126" y="122" width="36" height="22" rx="8" fill="{D}"/>'
             f'<line x1="114" y1="130" x2="126" y2="130" stroke="{D}" stroke-width="5"/>')
    frente = (f'<circle cx="170" cy="275" r="20" fill="{L}" stroke="{D}" stroke-width="5"/>'
              f'<text x="170" y="283" font-size="22" font-family="Sora" font-weight="800" text-anchor="middle" fill="{D}">€</text>')
    k.pop("olhos", None)
    return _pessoa("#D9A07A", cab, "#3A3A48", frente, rosto, oculos_escuros=True, **k)


def svg(nome, **k):
    return {"tabi": tabi, "rosa": rosa, "tiago": tiago, "ana": ana, "burlao": burlao}[nome](**k)
