#!/usr/bin/env python3
"""Compara a voz de um video com o guiao previsto e mede a velocidade de cada fala.

  python3 controlar_voz.py video.mp4 guiao.json [--rapido] [--json relatorio.json]

guiao: cena.json / telemovel.json / episodio.json (campo falas[].texto), reel.json (scenes[].say)
ou um .txt com uma fala por linha.
Requer: pip install faster-whisper==1.2.1 ; ffmpeg. Os modelos descarregam-se na primeira vez (cerca de 5 GB).
"""
import argparse, difflib, json, os, re, subprocess, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor

os.environ.setdefault("HF_HUB_DISABLE_XET", "1")  # descarga HTTP simples: o cliente Xet usa outros servidores
import numpy as np

TURBO, GRANDE = "mobiuslabsgmbh/faster-whisper-large-v3-turbo", "large-v3"
QUASE = 0.7        # semelhanca a partir da qual uma palavra conta como «quase igual»
LEVES = set("a as o os e um de da do em no na".split())  # quase inaudiveis em portugues europeu: nunca assinalam sozinhas
PAUSA = 0.25       # silencios maiores do que isto nao contam para a velocidade
RAPIDO = 7.0       # silabas por segundo: acima disto, assinalar (ver SKILL.md, «Limites»)

# ---------- texto ----------
UNID = ("zero um dois tres quatro cinco seis sete oito nove dez onze doze treze catorze quinze "
        "dezasseis dezassete dezoito dezanove").split()
DEZ = "x x vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split()
CEM = "x cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos oitocentos novecentos".split()
IGUAIS = {"uma": "um", "duas": "dois", "dezesseis": "dezasseis", "dezessete": "dezassete", "dezenove": "dezanove"}


def extenso(n):
    if n < 20: return UNID[n]
    if n < 100: return DEZ[n // 10] + (f" e {UNID[n % 10]}" if n % 10 else "")
    if n == 100: return "cem"
    if n < 1000: return CEM[n // 100] + (f" e {extenso(n % 100)}" if n % 100 else "")
    if n < 1000000:
        m, r = divmod(n, 1000)
        liga = " e " if r and (r < 100 or r % 100 == 0) else " "
        return ("mil" if m == 1 else extenso(m) + " mil") + (liga + extenso(r) if r else "")
    return " ".join(UNID[int(c)] for c in str(n))


def palavras(texto):
    """Palavras em minusculas, sem acentos nem pontuacao, com os numeros por extenso."""
    t = re.sub(r"(?<=\d)[.\s](?=\d{3}\b)", "", texto).replace("%", " por cento ")
    t = re.sub(r"\d+", lambda m: f" {extenso(int(m.group()))} ", t)
    t = "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")
    return [IGUAIS.get(p, p) for p in re.findall(r"[a-z]+", t)]


def falado(texto):
    """Tira a marcacao [[...]] de tools/voz.py e fica com a parte lida em voz alta."""
    return re.sub(r"\[\[(.+?)\]\]", lambda m: re.sub(r"^en[\d.]*:", "", m.group(1).split("|")[0]), texto, flags=re.S)


def ler_guiao(caminho):
    with open(caminho, encoding="utf-8") as f:
        if not caminho.endswith(".json"):
            falas = [("", l.strip()) for l in f]
        else:
            d = json.load(f)
            falas = [(x.get("quem") or "", x.get("texto") or "") for x in d.get("falas", [])] or \
                    [("", x.get("say") or "") for x in d.get("scenes", [])]
    falas = [(q, falado(t)) for q, t in falas if palavras(falado(t))]
    if not falas: sys.exit(f"Nenhuma fala encontrada em {caminho}")
    return falas


def silabas(texto):
    """Contagem aproximada: um grupo de vogais por silaba, mais os hiatos com acento (ba-ú, sa-í)."""
    t = " ".join(palavras(texto))
    t = re.sub(r"([qg])u(?=[ei])", r"\1", t)
    return max(1, len(re.findall(r"[aeiouy]+", t)) + len(re.findall(r"[aeiou][íú]", texto.lower())))


# ---------- audio ----------
def ler_audio(video):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                       capture_output=True)
    if r.returncode or not r.stdout: sys.exit(f"Sem audio legivel em {video}: {r.stderr.decode()[-300:]}")
    return np.frombuffer(r.stdout, np.float32)


def transcrever(modelo, audio, nucleos):
    """[(palavra normalizada, inicio, fim)]. O guiao nunca e dado ao modelo: ele «ouviria» o que esperamos."""
    from faster_whisper import WhisperModel
    m = WhisperModel(modelo, device="cpu", compute_type="int8", cpu_threads=nucleos)
    segs, _ = m.transcribe(audio, language="pt", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
    out = []
    for s in segs:
        for w in s.words:
            ps = palavras(w.word)
            passo = (w.end - w.start) / max(1, len(ps))
            out += [(p, float(w.start + k * passo), float(w.start + (k + 1) * passo)) for k, p in enumerate(ps)]
    return out


# ---------- comparacao ----------
def semelhanca(a, b):
    return 1.0 if a == b else difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def alinhar(previstas, ouvidas):
    """Para cada palavra prevista, o indice da palavra ouvida que lhe corresponde (ou None), e a semelhanca."""
    n, m = len(previstas), len(ouvidas)
    custo = np.zeros((n + 1, m + 1), np.float32)
    custo[:, 0], custo[0, :] = np.arange(n + 1), np.arange(m + 1)
    cache = {}
    def sub(i, j):
        k = (previstas[i], ouvidas[j])
        if k not in cache: cache[k] = 1.5 * (1 - semelhanca(*k))
        return cache[k]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            custo[i, j] = min(custo[i - 1, j - 1] + sub(i - 1, j - 1), custo[i - 1, j] + 1, custo[i, j - 1] + 1)
    par, i, j = [(None, 0.0)] * n, n, m
    while i and j:
        if abs(custo[i, j] - custo[i - 1, j - 1] - sub(i - 1, j - 1)) < 1e-3:
            par[i - 1] = (j - 1, semelhanca(previstas[i - 1], ouvidas[j - 1])); i -= 1; j -= 1
        elif abs(custo[i, j] - custo[i - 1, j] - 1) < 1e-3: i -= 1
        else: j -= 1
    return par


def duracao(trecho):
    """Segundos de voz de uma fala, sem os silencios maiores do que PAUSA."""
    vazios = [trecho[i + 1][1] - trecho[i][2] for i in range(len(trecho) - 1)]
    return sum(b - a for _, a, b in trecho) + sum(v for v in vazios if 0 < v <= PAUSA)


def analisar(falas, escutas):
    """escutas: uma transcricao por modelo (a 1.a serve para os tempos). Um dicionario por fala."""
    previstas, dono = [], []
    for k, (_, t) in enumerate(falas):
        ps = palavras(t); previstas += ps; dono += [k] * len(ps)
    pares = [alinhar(previstas, [o[0] for o in e]) for e in escutas]
    res = []
    for k, (quem, texto) in enumerate(falas):
        idx = [i for i, d in enumerate(dono) if d == k]
        melhor = [max(p[i][1] for p in pares) for i in idx]
        ouvido, tempos = [], []
        for e, p in zip(escutas, pares):
            js = [p[i][0] for i in idx if p[i][0] is not None]
            trecho = e[min(js):max(js) + 1] if js else []
            ouvido.append(" ".join(o[0] for o in trecho)); tempos.append(trecho)
        base = next((t for t in tempos if t), [])
        # os modelos cortam o fim das palavras: fica a duracao mais longa das escutas
        dur = max(duracao(t) for t in tempos)
        certas = sum(s >= QUASE for s in melhor)
        # a velocidade so e fiavel quando a maior parte da fala foi reconhecida
        vel = silabas(texto) / dur if dur > 0.4 and certas >= 0.6 * len(idx) else None
        res.append({"fala": k + 1, "quem": quem, "texto": texto, "inicio": base[0][1] if base else None,
                    "palavras": len(idx), "reconhecidas": certas,
                    "falhadas": [previstas[i] for i, s in zip(idx, melhor) if s < QUASE and previstas[i] not in LEVES],
                    "quase": [previstas[i] for i, s in zip(idx, melhor) if QUASE <= s < 1],
                    "ouvido": ouvido, "silabas_s": round(vel, 1) if vel else None})
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("guiao")
    ap.add_argument("--rapido", action="store_true", help="uma so escuta (modelo turbo): mais falsos alarmes")
    ap.add_argument("--json", help="guardar tambem o relatorio em JSON")
    a = ap.parse_args()
    falas, audio = ler_guiao(a.guiao), ler_audio(a.video)
    modelos = [TURBO] if a.rapido else [TURBO, GRANDE]
    nucleos = max(1, (os.cpu_count() or 2) // len(modelos))
    with ThreadPoolExecutor(len(modelos)) as ex:
        escutas = list(ex.map(lambda m: transcrever(m, audio, nucleos), modelos))
    res = analisar(falas, escutas)

    total, certas = sum(r["palavras"] for r in res), sum(r["reconhecidas"] for r in res)
    vels = [r["silabas_s"] for r in res if r["silabas_s"]]
    print(f"{os.path.basename(a.video)}: {certas}/{total} palavras reconhecidas ({100 * certas / total:.0f} %)"
          + (f", velocidade mediana {np.median(vels):.1f} silabas/s" if vels else ""))
    for r in res:
        rapida = r["silabas_s"] and r["silabas_s"] > RAPIDO
        estado = "OUVIR " if r["falhadas"] else "RAPIDA" if rapida else "ok    "
        t = f"{int(r['inicio'] // 60)}:{r['inicio'] % 60:04.1f}" if r["inicio"] is not None else "  -   "
        print(f"\n{estado} {t}  {r['quem']}: {r['texto']}\n       {r['silabas_s'] or '?'} silabas/s" + (" (rapida)" if rapida else ""))
        if r["falhadas"]:
            print("       nao reconhecidas: " + ", ".join(r["falhadas"]))
            for m, o in zip(modelos, r["ouvido"]): print(f"       {m.split('/')[-1].replace('faster-whisper-', '')} ouviu: {o or '(nada)'}")
        if r["quase"]: print("       quase iguais: " + ", ".join(r["quase"]))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"video": a.video, "guiao": a.guiao, "modelos": modelos, "falas": res}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
