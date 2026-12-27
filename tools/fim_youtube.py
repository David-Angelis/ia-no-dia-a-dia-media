#!/usr/bin/env python3
"""Versao YouTube de um Reel: troca o botao final «Segue @ia.no.dia.a.dia» por «Subscreve o canal».

  python3 tools/fim_youtube.py reel.mp4 short.mp4 ["Subscreve o canal"]

Funciona com os videos de anim3d.py, telemovel.py e retro.py: encontra o botao lima do ultimo quadro e desenha o novo
no mesmo sitio e com o mesmo tamanho. So muda o botao; o som e copiado sem alteracoes. O Reel do Instagram fica como esta.
Requer: Pillow, NumPy, SciPy e FFmpeg.
"""
import json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

LIMA, AZUL = (215, 255, 58), (16, 32, 79)
FONTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Sora-800.ttf")
BORDA, ENTRADA = 6, 9  # px do contorno; quadros que o cartao final demora a aparecer (0,3 s a 30 fps)


def sondar(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries",
                        "stream=width,height,r_frame_rate,nb_read_packets", "-of", "json", video], capture_output=True, text=True, check=True)
    s = json.loads(r.stdout)["streams"][0]
    n, d = map(int, s["r_frame_rate"].split("/"))
    return s["width"], s["height"], n / d, int(s["nb_read_packets"])


def ultimos(video, w, h, fps, total, n):
    """Os ultimos n quadros, em RGB."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(max(0, (total - n - .5) / fps)), "-i", video, "-an",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    q = np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w, 3)
    if len(q) < n: sys.exit(f"{video}: esperava {n} quadros finais, li {len(q)}")
    return q[-n:]


def e_lima(q):
    return (np.abs(q.astype(np.int16) - LIMA) < (22, 22, 40)).all(-1)


def botao(q):
    """(x0, y0, x1, y1) do botao final, contorno incluido."""
    marcas, _ = ndimage.label(e_lima(q))
    w = q.shape[1]
    for s in ndimage.find_objects(marcas):
        y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
        if x1 - x0 > w * .5 and 80 < y1 - y0 < 180 and abs((x0 + x1) / 2 - w / 2) < 12:
            return x0 - BORDA, y0 - BORDA, x1 + BORDA, y1 + BORDA
    sys.exit("Botao final nao encontrado")


def desenhar(larg, alt, raio, texto):
    e = 4
    im = Image.new("RGBA", (larg * e, alt * e))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, larg * e - 1, alt * e - 1), raio * e, fill=LIMA, outline=AZUL, width=BORDA * e)
    f = ImageFont.truetype(FONTE, int(alt * .54) * e)
    if d.textlength(texto, font=f) > (larg - 60) * e: sys.exit("Texto demasiado largo para o botao")
    d.text((larg * e / 2, alt * e / 2), texto, font=f, fill=AZUL, anchor="mm")
    return im.resize((larg, alt), Image.LANCZOS)


def main(origem, destino, texto="Subscreve o canal"):
    w, h, fps, total = sondar(origem)
    q = ultimos(origem, w, h, fps, total, min(total, int(fps * 4)))
    x0, y0, x1, y1 = botao(q[-1])
    canto = e_lima(q[-1][y0 + BORDA:y0 + BORDA + 6, x0 + BORDA:x0 + BORDA + 6]).mean() > .5
    # faixa sem letras, por baixo do contorno: diz em que quadro o botao fica opaco
    faixa = e_lima(q[:, y0 + BORDA + 5:y0 + BORDA + 13, x0 + 60:x1 - 60]).mean((1, 2)) > .9
    cheio = len(q) - (np.argmin(faixa[::-1]) if not faixa.all() else len(q))
    ini = (total - len(q) + cheio - ENTRADA) / fps
    with tempfile.TemporaryDirectory() as t:
        png = f"{t}/b.png"
        desenhar(x1 - x0, y1 - y0, 0 if canto else 40, texto).save(png)
        # entra um pouco mais depressa do que o botao antigo, para nunca se lerem os dois
        filtro = (f"[1:v]format=rgba,fade=in:st={ini:.4f}:d={4 / fps:.4f}:alpha=1[b];"
                  f"[0:v][b]overlay={x0}:{y0}:enable='gte(t,{ini:.4f})':shortest=1,format=yuv420p[v]")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", origem, "-loop", "1", "-framerate", f"{fps:g}", "-i", png,
                        "-filter_complex", filtro, "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "18", "-c:a", "copy", "-movflags", "+faststart", destino], check=True)
    print(f"ok {destino} botao={x0},{y0},{x1},{y1} raio={'0' if canto else '40'} entra={ini:.2f}s de {total / fps:.2f}s")


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4): sys.exit(__doc__)
    main(*sys.argv[1:])
