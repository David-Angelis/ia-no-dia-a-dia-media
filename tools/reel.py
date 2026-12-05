"""Gera um Reel vertical (1080x1920, 30 fps) com musica a partir de um ficheiro JSON.

Uso: python3 tools/reel.py <pasta-do-dia>/reel.json   -> escreve <pasta-do-dia>/reel.mp4
     python3 tools/reel.py <pasta-do-dia>/reel.json stills  -> so imagens-chave em /tmp/reel_stills/

Formato do JSON:
{
  "scenes": [
    {"kind": "hook",  "a": "frase 1", "b": "frase 2 (amarelo)"},           4 s
    {"kind": "label", "label": "...", "title": "...", "body": "..."},       4 s
    {"kind": "tip",   "num": "01", "title": "...", "card": "..."},          5 s
    {"kind": "end",   "title": "...", "cta": "..."}                         4 s
  ],
  "header": "..."    (opcional, texto no topo a direita; por defeito "Bons reflexos com IA")
  "music": 0,        variante 0..3
  "say" (opcional, em cada cena): texto lido pela voz off PT-PT (tools/voz.py); a cena dura o tempo necessario.
  "velocidade": 1.1  (opcional, voz: >1 mais devagar)
  "caption": "legenda do Reel"
}
Usar espaco inseparavel ( ) antes de ? ! : em frances; em portugues nao e preciso.
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music
try:
    import voz
except Exception:
    voz = None

W, H, FPS = 1080, 1920, 30
BG = (47, 91, 255); CARD = (74, 112, 255); ACC = (215, 255, 58); DARK = (16, 32, 79); TXT = (255, 255, 255); MUTED = (227, 233, 255); DIM = (111, 142, 255)
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts") + "/"
F = lambda n, s: ImageFont.truetype(FD + n, s)
HEAD = lambda s: F("Sora-800.ttf", s); SEMI = lambda s: F("Sora-600.ttf", s); MED = lambda s: F("Sora-400.ttf", s)
HANDLE = "@ia.no.dia.a.dia"; HEADER = "Bons reflexos com IA"
X0, MAXW = 96, W - 192
DUR = {"hook": 4, "label": 4, "tip": 5, "end": 4}

def elements(sc):
    k = sc["kind"]
    if k == "hook":
        return [(0.1, "text", sc["a"], HEAD(88), TXT, 50), (1.5, "text", sc["b"], HEAD(100), ACC, 0)]
    if k == "label":
        return [(0.1, "label", sc["label"], SEMI(40), ACC, 30), (0.5, "text", sc["title"], HEAD(100), TXT, 50),
                (1.4, "text", sc["body"], MED(54), MUTED, 0)]
    if k == "tip":
        return [(0.1, "num", sc["num"], HEAD(88), DARK, 40), (0.4, "text", sc["title"], HEAD(92), TXT, 50),
                (1.3, "card", sc["card"], MED(50), TXT, 0)]
    return [(0.1, "text", sc["title"], HEAD(96), TXT, 70), (1.2, "cta", sc["cta"], SEMI(46), DARK, 0)]

def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

ease = lambda x: 1 - (1 - max(0.0, min(1.0, x))) ** 3

def draw(els, t, tg, total):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    d.text((X0, 120), HANDLE, font=SEMI(36), fill=MUTED)
    d.text((W - X0, 120), HEADER, font=SEMI(36), fill=MUTED, anchor="ra")
    d.rounded_rectangle((X0, 196, W - X0, 206), 5, fill=DIM)
    d.rounded_rectangle((X0, 196, X0 + max(10, int((W - 2 * X0) * tg / total)), 206), 5, fill=ACC)
    blocks, y = [], 0
    for st, kind, text, font, col, gap in els:
        boxed = kind in ("card", "cta")
        lines = wrap(d, text, font, MAXW - 112 if boxed else MAXW)
        lh = int(font.size * (1.35 if boxed else 1.12))
        h = 200 if kind == "num" else lh * len(lines) + (104 if boxed else 0)
        blocks.append((st, kind, lines, font, col, lh, h, y)); y += h + gap
    top = (H - y) // 2 + 40
    for st, kind, lines, font, col, lh, h, by in blocks:
        p = ease((t - st) / 0.45)
        if p <= 0: continue
        yy = top + by + int((1 - p) * 50); a = int(255 * p)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        if kind in ("card", "cta"):
            ld.rounded_rectangle((X0, yy, W - X0, yy + h), 36, fill=(CARD if kind == "card" else ACC) + (a,))
            if kind == "card": ld.rectangle((X0, yy + 30, X0 + 10, yy + h - 30), fill=ACC + (a,))
            for i, ln in enumerate(lines): ld.text((X0 + 56, yy + 52 + i * lh), ln, font=font, fill=col + (a,))
        elif kind == "num":
            ld.ellipse((X0, yy, X0 + 200, yy + 200), fill=ACC + (a,))
            ld.text((X0 + 100, yy + 100), lines[0], font=font, fill=col + (a,), anchor="mm")
        else:
            for i, ln in enumerate(lines): ld.text((X0, yy + i * lh), ln, font=font, fill=col + (a,))
        img.paste(layer, (0, 0), layer)
    return img

def main(path, mode="render"):
    spec = json.load(open(path)); d = os.path.dirname(os.path.abspath(path))
    global HEADER; HEADER = spec.get("header", HEADER)
    work = "/tmp/reel_work"; os.makedirs(work, exist_ok=True)
    voiced = any(s.get("say") for s in spec["scenes"])
    durs = []
    for i, s in enumerate(spec["scenes"]):
        dd = DUR[s["kind"]]
        if s.get("say"):
            L = voz.falar(s["say"], f"{work}/say{i}.wav", spec.get("velocidade", 1.1))
            dd = max(dd, L + 0.7)
        durs.append(dd)
    scenes = [(durs[i], elements(s)) for i, s in enumerate(spec["scenes"])]; total = sum(s[0] for s in scenes)
    if mode == "stills":
        os.makedirs("/tmp/reel_stills", exist_ok=True); off = 0
        for i, (dur, els) in enumerate(scenes):
            draw(els, dur - 0.1, off + dur - 0.1, total).save(f"/tmp/reel_stills/{i}.png"); off += dur
        return
    off = 0; parts = []
    for i, (dur, els) in enumerate(scenes):
        tmp, fin = f"{work}/s{i}.part.mp4", f"{work}/s{i}.mp4"
        fade = "" if i == 0 else "fade=t=in:st=0:d=0.25:color=0x2F5BFF,"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-vf", fade + "format=yuv420p", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                              "-pix_fmt", "yuv420p", "-r", str(FPS), "-f", "mp4", tmp], stdin=subprocess.PIPE)
        for f in range(int(round(dur * FPS))):
            p.stdin.write(draw(els, f / FPS, off + f / FPS, total).tobytes())
        p.stdin.close()
        if p.wait() != 0: sys.exit(f"falhou cena {i}")
        os.replace(tmp, fin); parts.append(fin); off += dur
    open(f"{work}/list.txt", "w").write("".join(f"file '{x}'\n" for x in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{work}/list.txt", "-c", "copy", f"{work}/v.mp4"], check=True)
    music.make(total, f"{work}/m.wav", spec.get("music", 0))
    if voiced:
        vl = []
        for i, s in enumerate(spec["scenes"]):
            src = ["-i", f"{work}/say{i}.wav"] if s.get("say") else ["-f", "lavfi", "-i", "anullsrc=r=22050:cl=mono"]
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *src, "-af", f"apad=whole_dur={durs[i]:.3f}", "-t", f"{durs[i]:.3f}",
                            "-ar", "44100", "-ac", "2", f"{work}/vp{i}.wav"], check=True); vl.append(f"{work}/vp{i}.wav")
        open(f"{work}/alist.txt", "w").write("".join(f"file '{x}'\n" for x in vl))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{work}/alist.txt", "-c", "copy", f"{work}/voz.wav"], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{work}/v.mp4", "-i", f"{work}/voz.wav", "-i", f"{work}/m.wav",
                        "-filter_complex", "[2:a]volume=0.15[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                        os.path.join(d, "reel.mp4")], check=True)
    else:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{work}/v.mp4", "-i", f"{work}/m.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-16:TP=-1.5", "-shortest",
                        "-movflags", "+faststart", os.path.join(d, "reel.mp4")], check=True)
    print(f"reel.mp4 ({total}s) em {d}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "render")
