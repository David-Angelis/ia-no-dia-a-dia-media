"""Voz off em portugues de Portugal (voz open source "tugao", Piper, licenca de dados CC0).

Requer: pip install piper-tts
falar(texto, saida_wav, velocidade=1.25) -> duracao em segundos

Para uma diccao clara e estavel:
- o texto e dividido em frases e oracoes curtas (virgulas, e conjuncoes nas oracoes longas);
- cada oracao e sintetizada 3 vezes e fica a versao «mediana» (descarta as que derrapam:
  demasiado longas, demasiado curtas ou com volume irregular);
- articulacao mais estavel (noise_scale / noise_w baixos);
- nomes estrangeiros lidos com uma grafia fonetica (PRONUNCIA), so para a voz; as legendas ficam corretas;
- masterizacao final (MASTER).
velocidade = length_scale do Piper (>1 fala mais devagar).

Marcacao no texto:
- [[trecho]]               lido mais devagar (LENTO x velocidade) e com pausas mais longas;
- [[en:texto]]             lido com pronuncia inglesa (fonemas do espeak «en-us»), com a MESMA voz, um pouco
                           mais devagar (LENTO_EN); [[en1.6:palavra]] fixa outra velocidade so para esse trecho;
- [[falado|legenda]]       lido devagar como «falado», mostrado nas legendas como «legenda»
                           (ex.: [[mil novecentos e cinquenta e quatro|1954]]).
Use legenda(texto) para obter o texto limpo das legendas.
"""
import os, re, subprocess, tempfile, wave, warnings
import numpy as np
warnings.filterwarnings("ignore", category=DeprecationWarning)
from piper import PiperVoice, SynthesisConfig

_D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice")
_VOICE = None
PAUSA_VIRGULA = 0.22
PAUSA_FRASE = 0.5
CANDIDATOS = 3
LENTO = 1.3
LENTO_EN = 1.4      # ingles: um pouco mais devagar que o portugues
MAX_ORACAO = 85  # caracteres; acima disto corta numa conjuncao
MASTER = ("aresample=44100:resampler=soxr,highpass=f=90,equalizer=f=250:t=q:w=1.2:g=-3,"
          "equalizer=f=3200:t=q:w=1.5:g=3,equalizer=f=9000:t=q:w=1:g=1.5,deesser=i=0.4,"
          "acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,aecho=0.8:0.6:18:0.06,"
          "loudnorm=I=-16:TP=-1.5")
# grafia fonetica para nomes e termos estrangeiros (apenas para a voz).
# Nao acrescentar nomes que a voz ja le bem (ex.: "Turing" fica como esta).
PRONUNCIA = {
    "Bletchley Park": "Blétchli Parque",
    "bombes": "bombs",
    "Ada Lovelace": "Ada Lâvleice",
    "Lovelace": "Lâvleice",
    "Charles Babbage": "Charles Bábaje",
    "Babbage": "Bábaje",
    "Dartmouth": "Dártmâth",
    "ChatGPT": "Tchat G P T",
    "OpenAI": "Ópen Ei Ai",
    "Deep Blue": "Dip Blu",
    "AlphaGo": "Álfa Gô",
    "ImageNet": "Ímage Nét",
    "Transformers": "Transfórmers",
    "deepfake": "dípfeique",
    "deepfakes": "dípfeiques",
    "online": "onláine",
    "email": "imeil",
    "John McCarthy": "Djón Macárti",
    "McCarthy": "Macárti",
    "Marvin Minsky": "Márvin Mínsqui",
    "Minsky": "Mínsqui",
    "Nathaniel Rochester": "Natánial Rótchester",
    "Rochester": "Rótchester",
    "Claude Shannon": "Clód Xánon",
    "Shannon": "Xánon",
    "Rockefeller": "Róquefeler",
    "Allen Newell": "Álen Niúel",
    "Herbert Simon": "Hérbert Sáimon",
    "Simon": "Sáimon",
    "Ray Solomonoff": "Rei Sólomonof",
    "Oliver Selfridge": "Óliver Sélfridj",
    "New Hampshire": "Niu Râmpxer",
    "Joseph Weizenbaum": "Djózef Váizenbaum",
    "Weizenbaum": "Váizenbaum",
    "ELIZA": "Elíza",
    "Freddy": "Frédi",
    "Eliza Doolittle": "Elíza Dúlitel",
    "Bernard Shaw": "Bérnard Xó",
    "Carl Rogers": "Carl Ródjers",
    "Rogers": "Ródjers",
    "DOCTOR": "Dóctor",
    "IBM": "í bê ême",
    "chatbot": "tchátebót",
    "chatbots": "tchátebóts",
    "Harvard": "Hárvard",
    "Stanford": "Stánford",
    "Carnegie Mellon": "Cárnegui Mélon",
}

def _voice():
    global _VOICE
    if _VOICE is None:
        _VOICE = PiperVoice.load(os.path.join(_D, "pt_PT-tugao-medium.onnx"),
                                 config_path=os.path.join(_D, "pt_PT-tugao-medium.onnx.json"))
    return _VOICE

def _fonetica(texto):
    for k in sorted(PRONUNCIA, key=len, reverse=True):
        texto = re.sub(rf"\b{re.escape(k)}\b", PRONUNCIA[k], texto)
    return texto

def _cortar(oracao):
    """Corta oracoes longas antes de 'e', 'que', 'mas', 'onde', 'porque', 'como', 'para', 'quando'."""
    if len(oracao) <= MAX_ORACAO:
        return [oracao]
    m = None
    for mm in re.finditer(r"\s(?=(e|que|mas|onde|porque|como|para|quando)\s)", oracao):
        if 25 <= mm.start() <= len(oracao) - 20:
            if m is None or abs(mm.start() - len(oracao) / 2) < abs(m.start() - len(oracao) / 2):
                m = mm
    if m is None:
        return [oracao]
    return _cortar(oracao[:m.start()].strip()) + _cortar(oracao[m.start():].strip())

_MARCA = re.compile(r"\[\[(.+?)\]\]", re.S)

def legenda(texto):
    """Texto para as legendas: tira a marcacao [[...]] e usa a parte depois de | quando existe."""
    return _MARCA.sub(lambda m: re.sub(r"^en(\d+(?:\.\d+)?)?:", "", m.group(1).split("|")[-1]), texto)

def _segmentos(texto):
    """[(texto, lento)] a partir da marcacao [[...]]."""
    out, pos = [], 0
    for m in _MARCA.finditer(texto):
        if m.start() > pos: out.append((texto[pos:m.start()], False))
        out.append((m.group(1).split("|")[0], True)); pos = m.end()
    if pos < len(texto): out.append((texto[pos:], False))
    res = []
    for t, l in out:
        if not t.strip(" ,"): continue
        t = t.strip(" ")
        m = re.match(r"en(\d+(?:\.\d+)?)?:", t) if l else None
        res.append((t[m.end():], l, "en" + (m.group(1) or "")) if m else (t, l, "pt"))
    return res

def _partes(texto):
    """[(trecho, pausa_depois, lento, lingua)]"""
    res = []
    segs = _segmentos(texto)
    for n, (seg, lento, lingua) in enumerate(segs):
        seg = seg.lstrip(", ").strip()
        ps = _partes_simples(seg)
        if ps and n < len(segs) - 1 and ps[-1][1] == 0.0:
            ps[-1] = (ps[-1][0], PAUSA_FRASE if re.search(r"[.!?…:]$", ps[-1][0]) else PAUSA_VIRGULA)
        if lingua.startswith("en"):  # nome/titulo em ingles: um so trecho, lido de seguida
            ps = [(seg.rstrip(",. "), ps[-1][1] if ps else 0.0)]
        junto = lingua.startswith("en") and n < len(segs) - 1 and segs[n + 1][2].startswith("en")
        for k, (t, pausa) in enumerate(ps):
            if junto and k == len(ps) - 1: pausa = 0.07  # dois trechos ingleses seguidos: quase sem pausa
            else: pausa = pausa * (1.4 if lento else 1.0)
            res.append((t, pausa, lento, lingua))
    return res

def _partes_simples(texto):
    """[(trecho, pausa_depois)]"""
    out = []
    frases = [f for f in re.split(r"(?<=[.!?…:])\s+", texto.strip()) if f]
    for i, fr in enumerate(frases):
        oracoes = []
        for o in [o for o in re.split(r"(?<=[,;])\s+", fr) if o]:
            # oracoes muito curtas («afinal,», «hoje,») isoladas soam mal: juntar a vizinha
            if oracoes and (len(o) < 14 or len(oracoes[-1]) < 14):
                oracoes[-1] += " " + o
            else:
                oracoes.append(o)
        for j, o in enumerate(oracoes):
            pedacos = _cortar(o)
            for k, p in enumerate(pedacos):
                if k < len(pedacos) - 1: pausa = 0.08
                elif j < len(oracoes) - 1: pausa = PAUSA_VIRGULA
                elif i < len(frases) - 1: pausa = PAUSA_FRASE
                else: pausa = 0.0
                out.append((p, pausa))
    return out

def _sintetizar(v, trecho, cfg):
    pcm = bytearray()
    for chunk in v.synthesize(trecho, syn_config=cfg):
        pcm += chunk.audio_int16_bytes
    return bytes(pcm)

def _irregularidade(pcm, sr):
    """Variacao de volume entre janelas de 50 ms (as derrapagens costumam ter picos ou buracos)."""
    a = np.frombuffer(pcm, dtype=np.int16).astype(np.float32)
    n = int(sr * 0.05)
    if len(a) < n * 4: return 0.0
    rms = np.sqrt(np.mean(a[: len(a) // n * n].reshape(-1, n) ** 2, axis=1)) + 1
    return float(np.std(np.diff(np.log(rms))))

# siglas lidas a inglesa, com a mesma voz (aplicado automaticamente fora da marcacao [[...]])
EN_AUTO = {"MIT": "[[en1.2:M I T|MIT]]"}

def _en_auto(texto):
    partes = re.split(r"(\[\[.*?\]\])", texto, flags=re.S)
    for i in range(0, len(partes), 2):
        for k, v in EN_AUTO.items():
            partes[i] = re.sub(rf"\b{re.escape(k)}\b", v, partes[i])
    return "".join(partes)

def falar(texto, saida_wav, velocidade=1.25):
    texto = _en_auto(texto)
    v = _voice()
    sr = v.config.sample_rate
    pcm = bytearray()
    for trecho, pausa, lento, lingua in _partes(texto):
        cands = []
        for c in range(CANDIDATOS):
            fator = (float(lingua[2:]) if len(lingua) > 2 else LENTO_EN) if lingua.startswith("en") else (LENTO if lento else 1.0)
            cfg = SynthesisConfig(length_scale=velocidade * fator, noise_scale=0.35 + 0.05 * c, noise_w_scale=0.5)
            if lingua.startswith("en"):
                v.config.espeak_voice = "en-us"
                try:
                    cands.append(_sintetizar(v, trecho, cfg))
                finally:
                    v.config.espeak_voice = "pt"
            else:
                cands.append(_sintetizar(v, _fonetica(trecho), cfg))
        durs = sorted(len(x) for x in cands)
        med = durs[len(durs) // 2]
        # entre as versoes de duracao proxima da mediana, fica a de volume mais regular
        bons = [x for x in cands if abs(len(x) - med) <= 0.12 * med] or cands
        pcm += min(bons, key=lambda x: _irregularidade(x, sr))
        pcm += b"\x00\x00" * int(sr * pausa)
    bruto = tempfile.mktemp(suffix=".wav")
    with wave.open(bruto, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(bytes(pcm))
    # masterizacao: 44,1 kHz, menos graves «abafados», mais presenca, de-esser, compressao, ambiente muito leve
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", bruto, "-af", MASTER, "-ar", "44100", saida_wav], check=True)
    os.remove(bruto)
    with wave.open(saida_wav, "rb") as w:
        return w.getnframes() / w.getframerate()
