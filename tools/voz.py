"""Voz off em portugues de Portugal (voz open source "tugao", Piper, licenca de dados CC0).

Requer: pip install piper-tts
falar(texto, saida_wav, velocidade=1.25) -> duracao em segundos

Para uma diccao mais clara, o texto e dividido em frases e oracoes (virgulas); cada parte e sintetizada
separadamente, com uma articulacao mais estavel (noise_scale/noise_w mais baixos), e unida com pausas:
PAUSA_VIRGULA depois de uma virgula, PAUSA_FRASE depois de um ponto.
velocidade = length_scale do Piper (>1 fala mais devagar).
"""
import os, re, subprocess, tempfile, wave, warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
from piper import PiperVoice, SynthesisConfig

_D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice")
_VOICE = None
PAUSA_VIRGULA = 0.22
PAUSA_FRASE = 0.5
MASTER = ("aresample=44100:resampler=soxr,highpass=f=90,equalizer=f=250:t=q:w=1.2:g=-3,"
          "equalizer=f=3200:t=q:w=1.5:g=3,equalizer=f=9000:t=q:w=1:g=1.5,deesser=i=0.4,"
          "acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,aecho=0.8:0.6:18:0.06,"
          "loudnorm=I=-16:TP=-1.5")

def _voice():
    global _VOICE
    if _VOICE is None:
        _VOICE = PiperVoice.load(os.path.join(_D, "pt_PT-tugao-medium.onnx"),
                                 config_path=os.path.join(_D, "pt_PT-tugao-medium.onnx.json"))
    return _VOICE

def _partes(texto):
    """[(trecho, pausa_depois)]"""
    out = []
    frases = [f for f in re.split(r"(?<=[.!?…:])\s+", texto.strip()) if f]
    for i, fr in enumerate(frases):
        oracoes = [o for o in re.split(r"(?<=,)\s+", fr) if o]
        for j, o in enumerate(oracoes):
            ultima = j == len(oracoes) - 1
            out.append((o, PAUSA_FRASE if ultima and i < len(frases) - 1 else (0.0 if ultima else PAUSA_VIRGULA)))
    return out

def falar(texto, saida_wav, velocidade=1.25):
    v = _voice()
    cfg = SynthesisConfig(length_scale=velocidade, noise_scale=0.5, noise_w_scale=0.6)
    sr = v.config.sample_rate
    pcm = bytearray()
    for trecho, pausa in _partes(texto):
        for chunk in v.synthesize(trecho, syn_config=cfg):
            pcm += chunk.audio_int16_bytes
        pcm += b"\x00\x00" * int(sr * pausa)
    bruto = tempfile.mktemp(suffix=".wav")
    with wave.open(bruto, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(bytes(pcm))
    # masterizacao: 44,1 kHz, menos graves «abafados», mais presenca, de-esser, compressao, ambiente muito leve
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", bruto, "-af", MASTER, "-ar", "44100", saida_wav], check=True)
    os.remove(bruto)
    with wave.open(saida_wav, "rb") as w:
        return w.getnframes() / w.getframerate()
