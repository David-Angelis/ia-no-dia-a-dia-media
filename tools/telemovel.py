"""Reel no formato «ecrã de telemóvel» (para o público adulto), 1080x1920, 30 fps.

Uso: python3 tools/telemovel.py <pasta>/telemovel.json [stills]  -> <pasta>/reel.mp4 (ou /tmp/telemovel_stills/*.jpg)

Um telemóvel grande ocupa o ecrã: as mensagens chegam uma a uma, depois a conversa passa para uma app de IA que
analisa a mensagem. Vozes PT-PT (tools/voz.py), legendas grandes palavra a palavra, cartões lima, música original.

Campos do telemovel.json:
  "header", "music" (0..3), "velocidade", "fim": {"titulo", "cta", "fonte"}
  "ritmo" (opcional, defeito 1.0): multiplica a duração das vozes (1.08 = 8 % mais lento) ; "pausa" (defeito 0.3 s) entre falas
  "contacto": nome no topo da conversa (ex. «Filho (número novo)»), "numero": texto pequeno por baixo
  "estado_ia" (opcional): texto pequeno na app de IA (defeito «a verificar a mensagem»)
  "gancho": {"texto": "[Novo] número, mãe?" (até 22 letras, [palavra] a lima), "cor": "alerta" | "lima", "som": "impacto" | "sms" | "alarme", "volume": 0.4 (opcional, defeito 1: baixar se o som tapar a 1.ª palavra)}
  falas[]: "quem": voz (tabi, rosa, tiago, ana, burlao), "texto": o que se ouve (e se lê nas legendas)
           "ecra": "chat" (por defeito) | "ia" (app de IA com o Tabi) ; herdado pelas falas seguintes
           "msgs": [["eles" | "eu" | "ia", "texto da bolha"], ...] bolhas que aparecem durante a fala
           "titulo" + "emoji": cartão lima no topo (nome de tools/emoji.py) ; "coracao": true ; "destaque": [palavras]
           "carimbo": "BURLA" (carimbo vermelho por cima do telemóvel no fim da fala)
Modo captura (gravação REAL de uma conversa, em vez de bolhas desenhadas):
  "captura": {"ficheiro": "conversa.png", "titulo": "ChatGPT", "nota": "Conversa real"} (imagem alta com a conversa inteira)
  e em cada fala "mostra": [[fração da fala, y em px da imagem], ...] (até onde a conversa está visível)
  e "marca": [fração, x0, y0, x1, y1] (moldura lima à volta de uma resposta). Modelo: 2027-01-05/adultos/telemovel.json
Modelo: exemplos/telemovel/telemovel.json
"""
import functools, json, os, re, shutil, subprocess, sys
import numpy as np, wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim, anim3d, emoji, music, personagens, voz

FPS = 30
AQUI = os.path.dirname(os.path.abspath(__file__))
WORK = "/tmp/telemovel_work"


def linha_temporal(spec):
    vel = spec.get("velocidade", 1.12)
    ritmo, pausa = spec.get("ritmo", 1.0), spec.get("pausa", 0.3)  # como em anim3d: ritmo > 1 = vozes mais lentas
    segs, audios, bolhas, mostra, t, ecra = [], [], [], [], 0.15, "chat"
    for i, fl in enumerate(spec["falas"]):
        ecra = fl.get("ecra", ecra)
        q = fl["quem"]
        a = anim.gerar_voz(q, fl["texto"], round(anim.VEL.get(q, vel) * ritmo, 3))
        d = len(a) / 44100
        msgs = fl.get("msgs", [])
        tot = sum(len(m[1]) + 12 for m in msgs) or 1; acc = t
        for lado, txt in msgs:
            bolhas.append({"t": 0 if (i == 0 and acc == t) else acc, "lado": lado, "texto": txt, "app": ecra}); acc += d * (len(txt) + 12) / tot * 0.85
        card = {"titulo": fl["titulo"], "emoji": emoji.svg(fl.get("emoji", "light-bulb"), 110)} if fl.get("titulo") else None
        chave = {anim3d.limpar(p) for p in fl.get("destaque", [])}
        words = [{"w": w, "t0": a0, "t1": a1, "hl": bool(re.search(r"\d", w)) or anim3d.limpar(w) in chave}
                 for w, a0, a1 in anim3d.tempos_palavras(a, voz.legenda(fl["texto"]).split(), t)]
        if i == 0 and words: words[0]["t0"] = 0
        segs.append({"t0": t, "t1": t + d, "quem": q, "ecra": ecra, "words": words, "card": card,
                     "coracao": emoji.svg("red-heart", 190) if fl.get("coracao") else None, "carimbo": fl.get("carimbo"),
                     "marca": {"t": t + fl["marca"][0] * d, "caixa": fl["marca"][1:]} if fl.get("marca") else None})
        mostra += [{"t": 0 if (i == 0 and f == 0) else t + f * d, "y": y} for f, y in fl.get("mostra", [])]
        audios.append((t, a)); t += d + pausa
    total = t + 2.2
    tabi = personagens.svg("tabi", ecra="onda").replace("<svg ", '<svg width="74" height="94" ', 1)
    return {"dur": total, "header": spec.get("header", "IA NO DIA A DIA"), "fim": spec["fim"], "gancho": spec.get("gancho"),
            "contacto": spec.get("contacto", "Desconhecido"), "numero": spec.get("numero", ""), "estado_ia": spec.get("estado_ia", "a verificar a mensagem"), "segs": segs,
            "bolhas": bolhas, "tabi": tabi, "captura": dict(spec["captura"], mostra=mostra) if spec.get("captura") else None}, audios


def blip(sr=44100):
    t = np.arange(int(0.09 * sr)) / sr
    return (0.18 * np.sin(2 * np.pi * (880 + 900 * t / 0.09) * t) * np.exp(-t * 35)).astype(np.float32)


def main(path, modo="render"):
    spec = json.load(open(path)); pasta = os.path.dirname(os.path.abspath(path))
    anim3d.preparar_node()
    tl, audios = linha_temporal(spec)
    web = f"{WORK}/web"; shutil.rmtree(web, ignore_errors=True); os.makedirs(web)
    shutil.copy(os.path.join(AQUI, "telemovel", "cena.html"), f"{web}/index.html")
    shutil.copy(os.path.join(AQUI, "fonts", "Sora-800.ttf"), web); shutil.copy(os.path.join(AQUI, "fonts", "Sora-600.ttf"), web)
    if spec.get("captura"): shutil.copy(os.path.join(pasta, spec["captura"]["ficheiro"]), f"{web}/captura.png")
    json.dump(tl, open(f"{web}/tl.json", "w"), ensure_ascii=False)
    if modo == "stills":
        ts = ([0, 0.4] if tl["gancho"] else []) + [max(0.05, s["t1"] - 0.2) for s in tl["segs"]] + [tl["dur"] - 0.5]
        out = "/tmp/telemovel_stills"
    else:
        ts = [i / FPS for i in range(int(tl["dur"] * FPS))]; out = f"{WORK}/fr"
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    json.dump(ts, open(f"{WORK}/tempos.json", "w"))
    srv = anim3d.servidor(web)
    try:
        subprocess.run(["node", os.path.join(anim3d.DIR3D, "render.js"), f"http://127.0.0.1:{srv.server_address[1]}/index.html", out, f"{WORK}/tempos.json"],
                       check=True, cwd=anim3d.DIR3D)
    finally:
        srv.shutdown()
    if modo == "stills":
        print("stills:", len(ts), "duracao", round(tl["dur"], 1), "->", out); return
    sr = 44100; mix = np.zeros(int(tl["dur"] * sr), np.float32)
    def junta(t0, a):
        i = int(t0 * sr); mix[i:i + len(a)] += a[: max(0, len(mix) - i)]
    for t0, a in audios: junta(t0, a)
    for b in tl["bolhas"]:
        if b["t"] > 0.2: junta(b["t"], blip())
    for m in (tl["captura"] or {}).get("mostra", []):
        if m["t"] > 0.2: junta(m["t"], blip())
    if spec.get("gancho"): junta(0, anim3d.som_gancho(spec["gancho"].get("som", "impacto")) * spec["gancho"].get("volume", 1))
    with wave.open(f"{WORK}/voz.wav", "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    music.make(tl["dur"], f"{WORK}/m.wav", spec.get("music", 0))
    dest = os.path.join(pasta, "reel.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{out}/%05d.jpg", "-i", f"{WORK}/voz.wav", "-i", f"{WORK}/m.wav",
                    "-filter_complex", "[2:a]volume=0.12[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5,aresample=44100,alimiter=limit=0.8:level=0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", dest], check=True)
    print("ok", dest, round(tl["dur"], 1), "s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "render")
