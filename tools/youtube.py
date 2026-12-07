"""Gera um episodio YouTube 16:9 (1920x1080, 30 fps) com voz off PT-PT, legendas, musica e miniatura.
Estilo C: azul #2F5BFF, lima #D7FF3A, fonte Sora.

Uso: python3 tools/youtube.py <pasta>/episodio.json [stills]
Escreve <pasta>/episodio.mp4, <pasta>/miniatura.png e <pasta>/legendas.srt

Formato do JSON:
{
  "serie": "Historia da IA", "numero": 1, "titulo": "Podem as maquinas pensar?",
  "miniatura": {"linha1": "...", "linha2": "...", "destaque": "1950"},
  "music": 2,
  "scenes": [
    {"kicker": "...", "title": "...", "big": "1936" (opcional, numero/ano em destaque),
     "points": ["frase curta", ...] (0 a 3, aparecem ao longo da cena),
     "narration": "texto lido pela voz off",
     "ecra": "grafico" (opcional: ecra do robo Tabi: grafico, onda, telefone, check, alerta)}
  ],
  "description": "descricao YouTube", "tags": ["..."]
}
O robo Tabi apresenta o episodio a direita: boca sincronizada com a voz, pisca os olhos, mexe-se.
Os numeros em destaque ("big") contam ate ao valor; cada cena entra com uma cortina lima.
"""
import json, os, re, subprocess, sys, wave
from PIL import Image, ImageChops, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music, voz, numpy as np
import anim as personagens_anim

W, H, FPS = 1920, 1080, 30
BG = (47, 91, 255); CARD = (74, 112, 255); ACC = (215, 255, 58); DARK = (16, 32, 79); TXT = (255, 255, 255)
MUTED = (227, 233, 255); DIM = (111, 142, 255)
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts") + "/"
F = lambda w, s: ImageFont.truetype(FD + f"Sora-{w}.ttf", s)
HANDLE = "@ia.no.dia.a.dia"
PAD = 0.9  # silencio no fim de cada cena (s)
CW = 1380  # largura util do conteudo (a direita fica o Tabi)
TABI_H = 600; TABI_X = 1640; TABI_BASE = H - 30

def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def chunks(text, maxc=80):
    """Divide a narracao em legendas curtas."""
    out = []
    for s in re.split(r"(?<=[.!?])\s+", text.strip()):
        while len(s) > maxc:
            cut = s.rfind(",", 0, maxc)
            if cut < 30: cut = s.rfind(" ", 0, maxc)
            out.append(s[:cut + 1].strip()); s = s[cut + 1:].strip()
        if s: out.append(s)
    merged = []
    for c in out:
        if merged and len(c) < 25 and len(merged[-1]) + len(c) < 115: merged[-1] += " " + c
        else: merged.append(c)
    return merged

def ImageChops_mask(img):
    """Mascara dos pixeis que nao sao a cor de fundo (para pousar o conteudo sobre o fundo animado)."""
    diff = ImageChops.difference(img, Image.new("RGB", (W, H), BG)).convert("L")
    return diff.point(lambda v: 255 if v > 0 else 0)

ease = lambda x: 1 - (1 - max(0.0, min(1.0, x))) ** 3

import math
BUBBLES = [(260, 820, 170, 0.07, 0.0), (1700, 900, 220, 0.05, 1.3), (1600, 260, 110, 0.09, 2.1), (900, 980, 90, 0.11, 0.7), (120, 300, 80, 0.08, 3.0)]
def background(tg):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    for x, y, r, sp, ph in BUBBLES:
        cx = x + 40 * math.sin(tg * sp + ph); cy = y + 30 * math.cos(tg * sp * 0.8 + ph)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(60, 102, 255))
    return img

def frame(spec, sc, t, dur, sub, tg, total, bg=True):
    img = background(tg) if bg else Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    d.text((120, 80), HANDLE, font=F(600, 30), fill=MUTED)
    d.text((W - 120, 80), f"{spec['serie']} · Ep. {spec['numero']}", font=F(600, 30), fill=MUTED, anchor="ra")
    d.rounded_rectangle((120, 140, W - 120, 148), 4, fill=DIM)
    d.rounded_rectangle((120, 140, 120 + max(8, int((W - 240) * tg / total)), 148), 4, fill=ACC)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    x0 = 120; textx = x0
    if sc.get("big"):
        p = ease(t / 0.6); a = int(255 * p)
        bf = F(800, 150 if len(sc["big"]) <= 4 else 110)
        ld.text((x0, 300 + int((1 - p) * 40)), contar(sc["big"], t), font=bf, fill=ACC + (a,))
        textx = x0 + int(ld.textlength(sc["big"], font=bf)) + 90
    maxw = CW - textx
    y = 260
    p = ease((t - 0.1) / 0.5); a = int(255 * p)
    kf = F(800, 26); kw = int(ld.textlength(sc["kicker"].upper(), font=kf))
    ld.rounded_rectangle((textx, y, textx + kw + 44, y + 52), 26, fill=ACC + (a,))
    ld.text((textx + 22, y + 26), sc["kicker"].upper(), font=kf, fill=DARK + (a,), anchor="lm")
    y += 84
    tf = F(800, 76)
    for i, ln in enumerate(wrap(ld, sc["title"], tf, maxw)):
        ld.text((textx, y + int((1 - p) * 30)), ln, font=tf, fill=TXT + (a,)); y += 88
    y += 30
    pts = sc.get("points", [])
    for k, pt in enumerate(pts):
        st = 1.2 + k * max(1.5, (dur - 3) / max(1, len(pts)))
        q = ease((t - st) / 0.5)
        if q <= 0: continue
        aa = int(255 * q); pf = F(400, 40)
        lines = wrap(ld, pt, pf, maxw - 60)
        ld.ellipse((textx, y + 14, textx + 20, y + 34), fill=ACC + (aa,))
        for ln in lines:
            ld.text((textx + 50, y), ln, font=pf, fill=MUTED + (aa,)); y += 54
        y += 18
    img.paste(layer, (0, 0), layer)
    if sub:
        sf = F(600, 40); d = ImageDraw.Draw(img)
        lines = wrap(d, sub, sf, CW - 160)
        bh = 60 * len(lines) + 36; by = H - 70 - bh
        d.rounded_rectangle((120, by, CW, by + bh), 24, fill=DARK)
        for i, ln in enumerate(lines):
            d.text(((120 + CW) // 2, by + 18 + i * 60 + 30), ln, font=sf, fill=TXT, anchor="mm")
    return img

def contar(big, t):
    """Numero em destaque a contar ate ao valor final nos primeiros 0,9 s."""
    dig = re.sub(r"\D", "", big)
    if not dig or t >= 0.9: return big
    n = int(dig); p = ease(t / 0.9)
    v = int(n - 40 + 40 * p) if re.fullmatch(r"1[0-9]{3}|20[0-9]{2}", dig) else int(n * p)
    txt = f"{v:,}".replace(",", " ") if " " in big else str(v)
    return re.sub(r"[\d ]*\d", txt, big, count=1)

_SPR = {}
def tabi_sprites():
    if not _SPR:
        nec = {("tabi", b, o, e, False) for b in (0, 1, 2) for o in (True, False) for e in ("grafico", "onda", "telefone", "check", "alerta")}
        for k, im in personagens_anim.sprites(nec).items():
            _SPR[k] = im.resize((int(im.width * TABI_H / im.height), TABI_H), Image.LANCZOS)
    return _SPR

def tabi(img, sc, t, tg, env, dur):
    i = int(t * FPS); v = env[i] if i < len(env) else 0
    boca = 2 if v > 0.6 else 1 if v > 0.22 else 0
    olhos = (tg % 3.7) > 0.13
    s = tabi_sprites()[("tabi", boca, olhos, sc.get("ecra", "grafico"), False)]
    fala = i < len(env) and v > 0.05
    bob = math.sin(tg * 2 * math.pi * 0.6) * 8 + (-abs(math.sin(tg * 2 * math.pi * 2.0)) * 6 if fala else 0)
    ang = math.sin(tg * 1.3) * 2.5
    s2 = s.rotate(ang, resample=Image.BICUBIC, expand=False)
    d = ImageDraw.Draw(img)
    d.ellipse((TABI_X - 170, TABI_BASE - 26, TABI_X + 170, TABI_BASE + 10), fill=(40, 78, 230))
    img.paste(s2, (int(TABI_X - s2.width / 2), int(TABI_BASE - s2.height + bob)), s2)

def cortina(img, t, primeira):
    """Cortina lima que abre cada cena (exceto a primeira)."""
    if primeira or t >= 0.45: return
    x = int(W * ease(t / 0.45)); d = ImageDraw.Draw(img)
    d.rectangle((x, 0, W, H), fill=ACC)
    d.rectangle((x - 18, 0, x, H), fill=DARK)

def srt_time(s):
    h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h:02d}:{m:02d}:{int(sec):02d},{int((sec % 1) * 1000):03d}"

def thumbnail(spec, out):
    m = spec["miniatura"]; img = Image.new("RGB", (1280, 720), BG); d = ImageDraw.Draw(img)
    d.rounded_rectangle((70, 60, 70 + int(d.textlength(spec["serie"].upper(), font=F(800, 30))) + 50, 116), 28, fill=ACC)
    d.text((95, 88), spec["serie"].upper(), font=F(800, 30), fill=DARK, anchor="lm")
    y = 170
    for ln in wrap(d, m["linha1"], F(800, 96), 760):
        d.text((70, y), ln, font=F(800, 96), fill=TXT); y += 108
    for ln in wrap(d, m.get("linha2", ""), F(600, 44), 760):
        d.text((70, y + 10), ln, font=F(600, 44), fill=ACC); y += 56
    if m.get("destaque"):
        d.ellipse((880, 170, 1220, 510), fill=ACC)
        d.text((1050, 340), m["destaque"], font=F(800, 110 if len(m["destaque"]) <= 4 else 80), fill=DARK, anchor="mm")
    d.text((70, 650), f"Ep. {spec['numero']} · {HANDLE}", font=F(600, 30), fill=MUTED)
    img.save(out)

def main(path, mode="render"):
    spec = json.load(open(path)); d = os.path.dirname(os.path.abspath(path))
    work = "/tmp/yt_work"; os.makedirs(work, exist_ok=True)
    durs, subs_all, t0 = [], [], 0.0
    for i, sc in enumerate(spec["scenes"]):
        wavp = f"{work}/v{i}.wav"
        if mode == "stills" and os.path.exists(wavp):
            with wave.open(wavp) as w: L = w.getnframes() / w.getframerate()
        else:
            L = voz.falar(sc["narration"], wavp, spec.get("velocidade", 1.05))
        dur = L + PAD; durs.append(dur)
        cs = chunks(voz.legenda(sc["narration"])); tot = sum(len(c) for c in cs); acc = 0.0; sl = []
        for c in cs:
            a = acc / tot * L; acc += len(c); b = acc / tot * L
            sl.append((a, b, c)); subs_all.append((t0 + a, t0 + b, c))
        sc["_subs"] = sl; t0 += dur
    total = sum(durs)
    thumbnail(spec, os.path.join(d, "miniatura.png"))
    with open(os.path.join(d, "legendas.srt"), "w") as f:
        for k, (a, b, c) in enumerate(subs_all, 1): f.write(f"{k}\n{srt_time(a)} --> {srt_time(b)}\n{c}\n\n")
    if mode == "stills":
        os.makedirs("/tmp/yt_stills", exist_ok=True); off = 0
        for i, sc in enumerate(spec["scenes"]):
            t = durs[i] - 1.2; sub = next((c for a, b, c in sc["_subs"] if a <= t < b), sc["_subs"][-1][2])
            im = frame(spec, sc, t, durs[i], sub, off + t, total); tabi(im, sc, 0.5, off + t, [0.8] * 30, durs[i])
            im.save(f"/tmp/yt_stills/{i}.png"); off += durs[i]
        print(f"duracao prevista {total:.0f}s"); return
    parts, off = [], 0.0
    for i, sc in enumerate(spec["scenes"]):
        tmp, fin = f"{work}/s{i}.part.mp4", f"{work}/s{i}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-vf", "format=yuv420p",
                              "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-tune", "animation", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp],
                             stdin=subprocess.PIPE)
        n = int(round(durs[i] * FPS)); last_key = None; layer = None
        with wave.open(f"{work}/v{i}.wav") as w:
            env = personagens_anim.envelope(np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768)
        pts_n = len(sc.get("points", []))
        starts = [1.2 + k * max(1.5, (durs[i] - 3) / max(1, pts_n)) for k in range(pts_n)]
        for f in range(n):
            t = f / FPS; sub = next((c for a, b, c in sc["_subs"] if a <= t < b), "")
            anim = t < 1.8 or any(abs(t - s0 - 0.25) < 0.3 for s0 in starts)
            key = (sub, round(t, 3) if anim else None, int((off + t) * 2))
            if key != last_key:
                full = frame(spec, sc, t, durs[i], sub, off + t, total, bg=False)
                layer = full; last_key = key; cmask = ImageChops_mask(full)  # conteudo sobre o fundo animado
            img = background(off + t); img.paste(layer, (0, 0), cmask)
            tabi(img, sc, t, off + t, env, durs[i]); cortina(img, t, i == 0)
            p.stdin.write(img.tobytes())
        p.stdin.close()
        if p.wait() != 0: sys.exit(f"falhou cena {i}")
        os.replace(tmp, fin); parts.append(fin); off += durs[i]
    open(f"{work}/list.txt", "w").write("".join(f"file '{x}'\n" for x in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{work}/list.txt", "-c", "copy", f"{work}/v.mp4"], check=True)
    # voz: cada cena com silencio no fim
    vl = []
    for i in range(len(durs)):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{work}/v{i}.wav", "-af", f"apad=whole_dur={durs[i]:.3f}",
                        "-ar", "44100", "-ac", "2", f"{work}/vp{i}.wav"], check=True); vl.append(f"{work}/vp{i}.wav")
    open(f"{work}/alist.txt", "w").write("".join(f"file '{x}'\n" for x in vl))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{work}/alist.txt", "-c", "copy", f"{work}/voz.wav"], check=True)
    music.make(total, f"{work}/m.wav", spec.get("music", 2))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{work}/v.mp4", "-i", f"{work}/voz.wav", "-i", f"{work}/m.wav",
                    "-filter_complex", "[2:a]volume=0.12[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                    os.path.join(d, "episodio.mp4")], check=True)
    print(f"episodio.mp4 ({total:.0f}s) em {d}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "render")
