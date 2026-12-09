"""Ilustracoes em relevo Fluent Emoji (Microsoft, licenca MIT), subconjunto em tools/emoji_fluent.json.

svg(nome, tamanho) -> SVG. LISTA = nomes disponiveis.
Se o nome nao estiver no subconjunto, tenta o pacote completo (npm i @iconify-json/fluent-emoji em /tmp/fluent).
"""
import json, os, subprocess

_D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "emoji_fluent.json")))
LISTA = sorted(_D["icons"])
_FULL = None


def _completo():
    global _FULL
    if _FULL is None:
        p = "/tmp/fluent/node_modules/@iconify-json/fluent-emoji/icons.json"
        if not os.path.exists(p):
            os.makedirs("/tmp/fluent", exist_ok=True)
            subprocess.run(["npm", "i", "-s", "--prefix", "/tmp/fluent", "@iconify-json/fluent-emoji"], check=False)
        _FULL = json.load(open(p))["icons"] if os.path.exists(p) else {}
    return _FULL


def svg(nome, tamanho=320):
    i = _D["icons"].get(nome) or _completo().get(nome)
    if not i:
        raise KeyError(f"emoji desconhecido: {nome} (ver tools/emoji.py LISTA)")
    w = i.get("width", _D["width"]); h = i.get("height", _D["height"])
    return f'<svg width="{tamanho}" height="{tamanho}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">{i["body"]}</svg>'
