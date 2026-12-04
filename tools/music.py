"""Musica original gerada por codigo (sem direitos de autor) para os Reels.

make(duracao_s, caminho_wav, variante) com variante 0..3 (progressao de acordes e tempo diferentes).
"""
import numpy as np, wave

VARIANTS = [
    (100, [[57, 60, 64], [53, 57, 60], [48, 55, 60], [55, 59, 62]], [45, 41, 48, 43]),  # Am F C G
    (96,  [[48, 52, 55], [55, 59, 62], [57, 60, 64], [53, 57, 60]], [48, 43, 45, 41]),  # C G Am F
    (104, [[50, 53, 57], [46, 50, 53], [48, 52, 55], [45, 48, 52]], [38, 46, 48, 45]),  # Dm Bb C Am
    (92,  [[52, 55, 59], [48, 52, 55], [55, 59, 62], [50, 54, 57]], [40, 48, 43, 50]),  # Em C G D
]

def make(dur, out, variant=0, seed=7):
    SR = 44100; bpm, chords, roots = VARIANTS[variant % len(VARIANTS)]; BEAT = 60 / bpm
    N = int(SR * dur); mix = np.zeros((N, 2)); rng = np.random.default_rng(seed)
    note = lambda m: 440 * 2 ** ((m - 69) / 12)
    def env(n, a=0.01, r=0.3):
        e = np.ones(n); ia = max(1, int(a * SR)); e[:ia] = np.linspace(0, 1, ia)
        return e * np.exp(-np.arange(n) / SR / r)
    def add(sig, start, pan=0.0, gain=1.0):
        i = int(start * SR)
        if i >= N: return
        j = min(N, i + len(sig)); s = sig[:j - i] * gain
        mix[i:j, 0] += s * (1 - pan); mix[i:j, 1] += s * (1 + pan)
    bar = 4 * BEAT
    for b in range(int(np.ceil(dur / bar))):
        c = chords[b % 4]; st = b * bar
        n = int(bar * SR); tt = np.arange(n) / SR
        pad = sum(np.sin(2 * np.pi * note(m) * tt) + 0.3 * np.sin(2 * np.pi * note(m) * 2.003 * tt) for m in c)
        add(pad * np.minimum(1, tt / 0.25) * np.minimum(1, (bar - tt) / 0.25), st, 0, 0.035)
        for k in (0, 2):
            n = int(1.5 * BEAT * SR); tt = np.arange(n) / SR
            add(np.sin(2 * np.pi * note(roots[b % 4]) * tt) * env(n, 0.005, 0.5), st + k * BEAT, 0, 0.22)
        if b >= 1:
            arp = [c[0] + 12, c[1] + 12, c[2] + 12, c[1] + 12]
            for k in range(8):
                n = int(0.4 * SR); tt = np.arange(n) / SR; f = note(arp[k % 4])
                add((np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt)) * env(n, 0.003, 0.12),
                    st + k * BEAT / 2, 0.35 if k % 2 else -0.35, 0.05)
        for k in range(4):
            bt = st + k * BEAT
            if k in (0, 2):
                n = int(0.3 * SR); tt = np.arange(n) / SR; f = 120 * np.exp(-tt * 25) + 45
                add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.12), bt, 0, 0.5)
            else:
                n = int(0.2 * SR); sn = np.convolve(rng.standard_normal(n) * env(n, 0.001, 0.06), np.ones(6) / 6, "same")
                add(sn, bt, 0, 0.12)
            n = int(0.05 * SR)
            add(np.diff(rng.standard_normal(n + 1)) * env(n, 0.001, 0.015), bt + BEAT / 2, 0.2, 0.05)
    fi = int(0.4 * SR); fo = int(2.0 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]; mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    mix /= np.max(np.abs(mix)) / 0.8
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
