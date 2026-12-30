"""Reel animado em 3D (personagens em blocos), 1080x1920, 30 fps. Le o MESMO cena.json que tools/anim.py.

Uso: python3 tools/anim3d.py <pasta>/cena.json [stills]   -> <pasta>/reel.mp4 (ou /tmp/anim3d_stills/*.jpg)

Requer: Node + Playwright (Chromium) e three.js: `cd tools/anim3d && npm install` (feito automaticamente se faltar).

Campos do cena.json (os de tools/anim.py, mais alguns opcionais):
  "header", "music", "velocidade", "fim": {"titulo", "cta", "fonte"}
  "ritmo" (opcional, por defeito 1.0): multiplica a duração das vozes (1.12 = 12 % mais lento) ; "pausa" (por defeito 0.3 s) entre falas
  "cenario": "sala" (defeito) | "cozinha" | "escritorio" | "aula" | "festa" (sala no dia a seguir a passagem de ano) | "natal" (sala com árvore de Natal, luzes, presentes e neve na janela; o Tabi põe um gorro de Pai Natal)
  "gorro" (opcional): true/false força o gorro de Pai Natal do Tabi noutro cenário (por defeito só no cenário natal)
  falas[]: "quem", "texto", "esq", "dir", "telefone", "chamada" (como em anim.py; esq/dir/telefone passam as falas seguintes)
           "titulo": quando uma fala TRAZ um titulo, aparece um cartao lima no topo durante essa fala (o gancho da 1.a fala
                     e os «Passo 1: ...» do Tabi). Titulos herdados nao repetem o cartao.
           "emoji": icone do cartao (nome de tools/emoji.py); por defeito escolhido automaticamente.
           "gesto": "fala" | "explica" | "aponta" | "festa" | "susto" (por defeito: Tabi explica, ou aponta nos «Passo/Pista»;
                    as outras personagens gesticulam com um braco).
           "destaque": lista de palavras a pintar de lima na legenda (alem dos numeros e das palavras do cartao).
  "gancho" (obrigatorio nos Reels novos): abertura de impacto durante a 1.a fala (texto gigante + vinheta + tremor + som + grande plano):
           {"texto": "ZERO no [trabalho]!" (ate 22 letras, [palavra] a lima), "cor": "alerta" (vermelho) | "lima",
            "som": "impacto" | "sms" | "alarme", "mensagem": {"de": "...", "texto": "..."} (opcional: notificacao que cai no ecra)}
           Substitui o cartao da 1.a fala. A capa do Reel deve ser um quadro do gancho (thumbnailOffset 800).
           "coracao": true numa fala (normalmente o conselho mais util do Tabi): um coracao pulsa no ecra durante essa fala,
                    para lembrar o gosto sem o pedir por palavras.
           "gesto": "parado" deixa os bracos quietos ; "susto" da uma cara assustada (olhos grandes, boca aberta), tambem quando a personagem se cala.
           "documento" (opcional numa fala): folha grande no ecra, com a personagem em baixo:
                    {"titulo": "...", "nota": "Reconstituição", "linhas": ["texto", "#frase escondida"], "revela": [0.4, 0.9]}
                    Uma linha com # e branca no branco ate um marcador lima a revelar entre essas fracoes da fala (sem "revela": ja revelada).
                    Modelo: 2027-01-04/jovens/cena.json.
           "centro": terceira personagem, atras e ao meio (passa as falas seguintes, como esq/dir).
           "imagem": {"svg": "ficheiro.svg" (na pasta do cena.json), "titulo": "...", "nota": "...", "carimbo": "INVENTADO!" (opcional)}: quadro grande no ecra.
           "medidor": [["CERTEZA", 100], ["VERDADE", 0]]: barras no topo, em vez do cartao.
           "som": "lata" | "fanfarra" | "falha" antes da fala ; "som_fim": o mesmo, no fim ; "pausa": silencio (s) depois desta fala ; "ritmo": so para esta fala ; "gesto": "puxa" (maos na cabeca, a puxar a panela).
  "aderecos" (opcional): {"tiago": ["panela"], "tabi": ["chapeu"]} ; "tristes": ["tiago"] (boca triste quando se cala). Modelo destes campos (e do cenario "festa"): 2027-01-02/jovens/cena.json.
           "camara": ["C"] (opcional): escolhe os planos desta fala (letras de PL em cena.html; "C" = personagem do centro).
           "mala": "tiago" (opcional): a personagem segura uma mala de viagem durante a fala.
           Quem fala sem estar em cena (voz ao telefone): a camara fica em quem ouve.
  "aderecos": {"cenario": ["impressora"]}: impressora avariada no escritorio, com o "chefe" (ao centro) a bater-lhe.
  "fim_youtube" (opcional): {"titulo", "cta"}: grava tambem short-youtube.mp4, igual ao Reel mas com este cartao final.
  Modelos: 2027-01-12/cena.json (chefe) e 2027-01-14/cena.json (cenario "aula", professor, mala).
  "jogo" (opcional, Reels em formato jogo de video): {"vidas": 3}. Mostra no topo as vidas (coracoes) e a pontuacao (★).
           Em cada fala, opcional: "nivel": "NÍVEL 1" (bandeira grande ao comecar a fala, com som), "pontos": 100 (a pontuacao
           sobe com «+100», clarao lima e som de moeda), "vida": -1 (um coracao parte-se, clarao vermelho, «-1 VIDA», som de erro).
           Modelo: exemplos/modo-jogo/cena.json.
Personagens: tabi, rosa, tiago, ana, burlao, chefe (sem voz), professor. Uma personagem nova num lado entra a saltar; a que sai desliza para fora.
O 1.o quadro ja mostra o cartao da 1.a fala e a 1.a palavra (gancho). Planos de camara automaticos: um por fala (falas longas tem dois), plano geral nas «festas» e no fim.
"""
import functools, http.server, json, os, re, shutil, subprocess, sys, threading
import numpy as np, wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim, emoji, music, voz

FPS = 30
AQUI = os.path.dirname(os.path.abspath(__file__))
DIR3D = os.path.join(AQUI, "anim3d")
WORK = os.environ.get("ANIM3D_WORK", "/tmp/anim3d_work")  # outra pasta permite gerar dois Reels ao mesmo tempo
X = {"esq": -1.15, "dir": 1.15, "centro": 0}
PARAGEM = {"para", "com", "uma", "que", "não", "nao", "dos", "das", "aos", "num", "numa", "teu", "tua", "isto", "isso", "mais", "como", "pelo", "pela"}


def preparar_node():
    if not os.path.exists(os.path.join(DIR3D, "node_modules", "three", "build", "three.module.js")):
        subprocess.run(["npm", "install", "--silent"], cwd=DIR3D, check=True)


def limpar(p):
    return re.sub(r"[^\wÀ-ÿ%€]", "", p).lower()


def tempos_palavras(a, ws, t, sr=44100):
    """Tempo de cada palavra alinhado com a voz: as frases (separadas por . , ! ? ; : …) ficam presas aos silêncios
    reais do áudio e, dentro de cada frase, as palavras repartem-se pelo número de letras."""
    if not ws: return []
    h = sr // 100; env = np.array([np.sqrt(np.mean(a[i:i + h] ** 2)) for i in range(0, len(a) - h, h)]) if len(a) > h else np.ones(1)
    voz_ = env > 0.08 * (np.percentile(env, 95) + 1e-9)
    idx = np.where(voz_)[0]
    ini, fim = (idx[0], idx[-1] + 1) if len(idx) else (0, len(env))
    gaps, k = [], ini
    while k < fim:  # silêncios de pelo menos 0,1 s no meio da fala
        if not voz_[k]:
            j = k
            while j < fim and not voz_[j]: j += 1
            if j - k >= 10: gaps.append((k, j))
            k = j
        else: k += 1
    blocos, cur = [], []
    for i, w in enumerate(ws):
        cur.append(w)
        if re.search(r"[.,!?;:…]$", w) and i < len(ws) - 1: blocos.append(cur); cur = []
    if cur: blocos.append(cur)
    nb = len(blocos) - 1
    if nb > 0 and len(gaps) >= nb:
        usados = sorted(sorted(gaps, key=lambda g: g[1] - g[0], reverse=True)[:nb])
        spans, s0 = [], ini
        for g0, g1 in usados: spans.append((s0, g0)); s0 = g1
        spans.append((s0, fim))
    else:
        blocos, spans = [ws], [(ini, fim)]
    out = []
    for bl, (a0, a1) in zip(blocos, spans):
        tot = sum(len(w) + 2 for w in bl); acc = a0 / 100
        for w in bl:
            dd = (a1 - a0) / 100 * (len(w) + 2) / tot
            out.append((w, t + acc, t + acc + dd)); acc += dd
    return out


def linha_temporal(spec, pasta="."):
    vel = spec.get("velocidade", 1.12)
    header = spec.get("header", "IA NO DIA A DIA")
    burla = "BURLA" in header.upper()
    estado = {"esq": None, "dir": None, "centro": None, "telefone": []}
    ritmo, pausa = spec.get("ritmo", 1.0), spec.get("pausa", 0.3)  # ritmo > 1: vozes mais lentas ; pausa: silêncio entre falas
    segs, audios, t = [], [], 0.15
    for i, fl in enumerate(spec["falas"]):
        mudou = segs and any(l in fl and fl[l] != estado[l] for l in ("esq", "dir", "centro"))
        if mudou: t += 0.55  # tempo para a personagem nova entrar
        for k in estado:
            if k in fl: estado[k] = fl[k]
        q = fl["quem"]
        a = anim.gerar_voz(q, fl["texto"], round(anim.VEL.get(q, vel) * fl.get("ritmo", ritmo), 3))
        d = len(a) / 44100
        texto = voz.legenda(fl["texto"])
        card = None
        if fl.get("titulo"):
            em = fl.get("emoji") or (("shield" if q == "tabi" else "warning") if burla else ("light-bulb" if q == "tabi" else "red-question-mark"))
            if q == "tabi" and fl.get("ecra") == "check": em = fl.get("emoji") or "check-mark-button"
            card = {"titulo": fl["titulo"], "emoji": emoji.svg(em, 120)}
        gesto = fl.get("gesto") or (("aponta" if re.match(r"(Passo|Pista|Dica|Regra)", fl.get("titulo") or "") else "explica") if q == "tabi" else "fala")
        chave = {limpar(p) for p in (fl.get("titulo") or "").split() if len(limpar(p)) >= 4 and limpar(p) not in PARAGEM}
        chave |= {limpar(p) for p in fl.get("destaque", [])}
        words = [{"w": w, "t0": t0w, "t1": t1w, "hl": bool(re.search(r"\d", w)) or limpar(w) in chave or limpar(w) == "ia"}
                 for w, t0w, t1w in tempos_palavras(a, texto.split(), t)]
        if i == 0 and words: words[0]["t0"] = 0  # gancho visivel logo no 1.o quadro
        segs.append({"quem": q, "t0": t, "t1": t + d, "env": anim.envelope(a).tolist(), "words": words, "card": card,
                     "gesto": gesto, "telefone": list(estado["telefone"]), "chamada": fl.get("chamada") if isinstance(fl.get("chamada"), str) else ("CHAMADA" if fl.get("chamada") else None),
                     "esq": estado["esq"], "dir": estado["dir"], "centro": estado["centro"], "documento": fl.get("documento"), "mala": fl.get("mala"), "medidor": fl.get("medidor"), "som": fl.get("som"), "som_fim": fl.get("som_fim"),
                     "imagem": dict(fl["imagem"], svg=open(os.path.join(pasta, fl["imagem"]["svg"])).read()) if fl.get("imagem") else None, "coracao": emoji.svg("red-heart", 190) if fl.get("coracao") else None})
        audios.append((t, a))
        t += d + fl.get("pausa", pausa)
    total = t + 2.2
    # presencas (quem esta em cada lado e quando)
    pres = []
    for lado in ("esq", "dir", "centro"):
        cur = None
        for i, s in enumerate(segs):
            if s[lado] != (cur and cur["nome"]):
                if cur: cur["t1"] = s["t0"] - 0.55
                cur = {"nome": s[lado], "x": X[lado], "t0": 0 if i == 0 else s["t0"]} if s[lado] else None
                if cur: pres.append(cur)
        if cur: cur["t1"] = total + 5
    # planos de camara
    planos, conta = [], {}
    for i, s in enumerate(segs):
        x = next((X[l] for l in ("esq", "centro") if s["quem"] == s[l]),
                 X["dir"] if s["quem"] == s["dir"] or not s["esq"] else X["esq"])  # voz fora de cena: a camara fica em quem ouve
        ini = 0 if i == 0 else s["t0"] - 0.3
        fim = segs[i + 1]["t0"] - 0.3 if i + 1 < len(segs) else s["t1"] + 0.1
        if s["documento"] or s["imagem"]:
            seq = ["D"]
        elif s["gesto"] == "festa":
            seq = ["W"]
        else:
            n = conta.get(s["quem"], 0); conta[s["quem"]] = n + 1
            alt = ("A", "O") if s["quem"] == "tabi" else ("A", "B")
            seq = [alt[(n + j) % 2] for j in range(max(1, int(np.ceil((fim - ini) / 2.6))))]  # um corte, no maximo, a cada 2,6 s
            if i == 0 and spec.get("gancho"): g0 = "H" if "panela" in spec.get("aderecos", {}).get(s["quem"], []) else "G"; seq = [g0] if g0 == "H" or fim - ini <= 1.8 else ["G", "A"]
        seq = spec["falas"][i].get("camara") or seq
        passo = (fim - ini) / len(seq)
        for j, tp in enumerate(seq):
            planos.append({"t0": ini + j * passo, "t1": ini + (j + 1) * passo, "tipo": tp, "x": x})
    planos.append({"t0": segs[-1]["t1"] + 0.1, "t1": total, "tipo": "W", "x": 0})
    if spec.get("gancho"): segs[0]["card"] = None
    jogo = None
    if spec.get("jogo"):
        ev = []
        for fl, s in zip(spec["falas"], segs):
            if fl.get("nivel"): ev.append({"t": max(0.05, s["t0"] - 0.25), "nivel": fl["nivel"]})
            # o efeito cai na palavra-chave: a 1.a exclamação depois da 1.a palavra («Burla!», «Ups!»)
            chave_t = next((w["t0"] for w in s["words"][1:] if re.search(r"[!…]$", w["w"])), s["t0"] + 0.35)
            if fl.get("pontos"): ev.append({"t": chave_t, "pontos": fl["pontos"]})
            if fl.get("vida"): ev.append({"t": chave_t, "vida": fl["vida"]})
        jogo = {"vidas": spec["jogo"].get("vidas", 3), "coracao": emoji.svg("red-heart", 74), "eventos": ev}
    elenco = sorted({p["nome"] for p in pres})
    tl = {"dur": total, "header": header, "cenario": spec.get("cenario", "sala"), "gorro": spec.get("gorro"), "fim": spec["fim"], "segs": segs, "gancho": spec.get("gancho"),
          "presencas": pres, "planos": planos, "elenco": elenco, "aderecos": spec.get("aderecos", {}), "tristes": spec.get("tristes", []), "jogo": jogo}
    return tl, audios


def som_gancho(tipo, sr=44100):
    """Efeito sonoro original (sintetizado) para a abertura."""
    n = int(1.1 * sr); t = np.arange(n) / sr; rng = np.random.default_rng(3)
    f = 150 * np.exp(-t * 9) + 38
    s = 0.75 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 4.5) + 0.22 * rng.standard_normal(n) * np.exp(-t * 28)
    if tipo == "sms":
        s *= 0.5
        for k, (t0, nota) in enumerate(((0.0, 1318.5), (0.13, 1760.0))):
            u = np.clip(t - t0, 0, None); s += 0.35 * (t >= t0) * np.sin(2 * np.pi * nota * u) * np.exp(-u * 9)
    elif tipo == "alarme":
        s += 0.22 * np.sign(np.sin(2 * np.pi * (880 + 220 * (np.floor(t * 8) % 2)) * t)) * (t < 0.55)
    return (s * 0.6).astype(np.float32)


def som_jogo(tipo, sr=44100):
    """Efeitos sonoros originais de 8 bits (onda quadrada sintetizada) para o modo jogo."""
    def nota(f, d, vol=0.22):
        t = np.arange(int(d * sr)) / sr
        return vol * np.sign(np.sin(2 * np.pi * f * t)) * np.minimum(1, (d - t) * 40)
    if tipo == "pontos": seq = [(988, .07), (1319, .16)]
    elif tipo == "vida": seq = [(392, .12), (311, .12), (233, .28)]
    else: seq = [(523, .08), (659, .08), (784, .08), (1047, .2)]
    return np.concatenate([nota(f, d) for f, d in seq]).astype(np.float32)


def som_comico(tipo, sr=44100):
    """Efeitos comicos originais (sintetizados): panela, fanfarra, falhanco."""
    def metal(f, d, vol):
        t = np.arange(int(d * sr)) / sr
        return vol * sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * q) for k, a, q in ((1, .5, 9), (2.76, .35, 12), (5.4, .25, 18), (8.9, .15, 26)))
    def sopro(f0, f1, d, vol=.09):
        t = np.arange(int(d * sr)) / sr; f = (f0 + (f1 - f0) * (t / d) ** 2) * (1 + .012 * np.sin(2 * np.pi * 6 * t))
        fase = 2 * np.pi * np.cumsum(f) / sr
        return vol * sum(np.sin(k * fase) / k for k in range(1, 7)) * np.minimum(1, t * 50) * np.minimum(1, (d - t) * 18)
    if tipo == "lata": seq = [metal(620, .11, .34), metal(560, .6, .28)]
    elif tipo == "fanfarra": seq = [sopro(392, 392, .11), sopro(523, 523, .11), sopro(659, 659, .11), sopro(784, 784, .42)]
    else: seq = [sopro(311, 311, .24), sopro(294, 294, .24), sopro(262, 208, .62)]
    return np.concatenate(seq).astype(np.float32)


def servidor(pasta):
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=pasta))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def codificar(quadros, work, dest):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{quadros}/%05d.jpg", "-i", f"{work}/voz.wav", "-i", f"{work}/m.wav",
                    "-filter_complex", "[2:a]volume=0.12[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5,aresample=44100,alimiter=limit=0.8:level=0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", dest], check=True)


def final_youtube(spec, tl, web, quadros, work, pasta):
    """Volta a gravar so os quadros do cartao final com "fim_youtube" e junta tudo em short-youtube.mp4."""
    if not spec.get("fim_youtube"): return
    json.dump(dict(tl, fim=spec["fim_youtube"]), open(f"{web}/tl.json", "w"), ensure_ascii=False)
    i0, n = int(tl["segs"][-1]["t1"] * FPS), int(tl["dur"] * FPS)
    json.dump([i / FPS for i in range(i0, n)], open(f"{work}/tempos_yt.json", "w"))
    srv = servidor(web)
    try:
        subprocess.run(["node", os.path.join(DIR3D, "render.js"), f"http://127.0.0.1:{srv.server_address[1]}/index.html", quadros, f"{work}/tempos_yt.json", "1080", "1920", str(i0)], check=True, cwd=DIR3D)
    finally:
        srv.shutdown()
    codificar(quadros, work, os.path.join(pasta, "short-youtube.mp4"))
    print("ok", os.path.join(pasta, "short-youtube.mp4"))


def main(path, modo="render"):
    spec = json.load(open(path)); pasta = os.path.dirname(os.path.abspath(path))
    preparar_node()
    tl, audios = linha_temporal(spec, pasta)
    shutil.rmtree(f"{WORK}/web", ignore_errors=True); os.makedirs(f"{WORK}/web")
    shutil.copy(os.path.join(DIR3D, "cena.html"), f"{WORK}/web/index.html")
    shutil.copy(os.path.join(DIR3D, "node_modules", "three", "build", "three.module.js"), f"{WORK}/web/")
    shutil.copy(os.path.join(AQUI, "fonts", "Sora-800.ttf"), f"{WORK}/web/")
    json.dump(tl, open(f"{WORK}/web/tl.json", "w"), ensure_ascii=False)
    if modo == "stills":
        ts = ([0, 0.4] if tl["gancho"] else []) + [max(0.05, (s["t0"] + s["t1"]) / 2) for s in tl["segs"]] + [tl["dur"] - 0.5]
        out = WORK.replace("_work", "_stills")
    else:
        ts = [i / FPS for i in range(int(tl["dur"] * FPS))]
        out = f"{WORK}/fr"
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    srv = servidor(f"{WORK}/web")
    try:
        n = min(os.cpu_count() or 1, 4) if len(ts) > 40 else 1  # varios Chromium em paralelo, cada um com um bloco de quadros
        passo, procs = -(-len(ts) // n), []
        for k in range(n):
            tp = f"{WORK}/tempos{k}.json"; json.dump(ts[k * passo:(k + 1) * passo], open(tp, "w"))
            procs.append(subprocess.Popen(["node", os.path.join(DIR3D, "render.js"), f"http://127.0.0.1:{srv.server_address[1]}/index.html", out, tp, "1080", "1920", str(k * passo)], cwd=DIR3D))
        if any([p.wait() for p in procs]): raise RuntimeError("render.js falhou")
    finally:
        srv.shutdown()
    if modo == "stills":
        print("stills:", len(ts), "duracao", round(tl["dur"], 1), "->", out); return
    sr = 44100; mix = np.zeros(int(tl["dur"] * sr), np.float32)
    for t0, a in audios:
        i = int(t0 * sr); mix[i:i + len(a)] += a[: len(mix) - i]
    if spec.get("gancho"):
        fx = som_gancho(spec["gancho"].get("som", "impacto")); mix[:len(fx)] += fx[:len(mix)]
    for s in tl["segs"]:
        if s["som"]:
            fx = som_comico(s["som"]); avanco = 0.72 if s["som"] == "fanfarra" else 0.2  # antes da voz, para nao a tapar
            i = int(max(0, s["t0"] - avanco) * sr); mix[i:i + len(fx)] += fx[: max(0, len(mix) - i)]
        if s["som_fim"]:
            fx = som_comico(s["som_fim"]); i = int((s["t1"] + 0.05) * sr); mix[i:i + len(fx)] += fx[: max(0, len(mix) - i)]
    if tl.get("jogo"):
        for e in tl["jogo"]["eventos"]:
            fx = som_jogo("pontos" if e.get("pontos") else "vida" if e.get("vida") else "nivel")
            i = int(e["t"] * sr); mix[i:i + len(fx)] += fx[: max(0, len(mix) - i)]
    with wave.open(f"{WORK}/voz.wav", "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    music.make(tl["dur"], f"{WORK}/m.wav", spec.get("music", 0))
    dest = os.path.join(pasta, "reel.mp4")
    codificar(out, WORK, dest)
    print("ok", dest, round(tl["dur"], 1), "s")
    final_youtube(spec, tl, f"{WORK}/web", out, WORK, pasta)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "render")
