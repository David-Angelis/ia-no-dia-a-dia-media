"""Voz off em portugues de Portugal (voz open source "tugao", Piper, licenca de dados CC0).

Requer: pip install piper-tts
falar(texto, saida_wav, velocidade=1.0) -> duracao em segundos
"""
import os, wave, warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
from piper import PiperVoice, SynthesisConfig

_D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice")
_VOICE = None

def _voice():
    global _VOICE
    if _VOICE is None:
        _VOICE = PiperVoice.load(os.path.join(_D, "pt_PT-tugao-medium.onnx"),
                                 config_path=os.path.join(_D, "pt_PT-tugao-medium.onnx.json"))
    return _VOICE

def falar(texto, saida_wav, velocidade=1.0):
    """velocidade > 1 fala mais devagar (length_scale)."""
    cfg = SynthesisConfig(length_scale=velocidade, sentence_silence=0.35)
    with wave.open(saida_wav, "wb") as w:
        _voice().synthesize_wav(texto, w, syn_config=cfg)
    with wave.open(saida_wav, "rb") as w:
        return w.getnframes() / w.getframerate()
