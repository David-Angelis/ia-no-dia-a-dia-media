# ia-no-dia-a-dia-media

Media publicos (estilo C: azul #2F5BFF, lima #D7FF3A, fonte Sora em tools/fonts) da conta Instagram **@ia.no.dia.a.dia** (IA para o grande publico, em portugues europeu).
O Buffer descarrega daqui as imagens e os videos atraves de `raw.githubusercontent.com`.

## Organizacao

- `AAAA-MM-DD/` : um dia de publicacao
  - `carrossel.json` + `carrossel-1.png ... carrossel-N.png` : publicacao das 12h30 (carrossel 4:5)
  - `reel.json` + `reel.mp4` : Reel das 19h00 (9:16, com musica original gerada)
- `tools/` : geradores
  - `python3 tools/carrossel.py AAAA-MM-DD/carrossel.json`
  - `python3 tools/reel.py AAAA-MM-DD/reel.json` (`stills` como 2.o argumento para pre-visualizar)
  - `python3 tools/anim.py AAAA-MM-DD/cena.json` : Reel animado 2D (Tabi + personagens)
  - `python3 tools/anim3d.py AAAA-MM-DD/cena.json` : o mesmo `cena.json` em 3D (personagens em blocos, legendas grandes palavra a palavra, cartoes «Passo»); requer Node + `npm install` em `tools/anim3d` (automatico)
  - Humor: cenário `festa`, adereços (panela, chapéu), quadro com carimbo, medidor certeza/verdade e efeitos cómicos no `anim3d.py`; modelo: `2027-01-02/jovens/cena.json`
  - `python3 tools/telemovel.py <pasta>/telemovel.json [stills]` : formato «ecrã de telemóvel» para o público adulto (mensagens, app de IA, carimbo); modelo: `exemplos/telemovel/telemovel.json`
  - `python3 tools/retro.py <pasta>/cena.json [stills]` : jogo de plataformas retro em pixel art original (o Tiago entra na televisão; inimigos = burlas); modelo: `exemplos/retro/cena.json`
  - Modo jogo (vidas, pontos, «NÍVEL», sons de 8 bits): campo `jogo` do `cena.json`; modelo: `exemplos/modo-jogo/cena.json`
  - Abertura de impacto: campo `gancho` do `cena.json` (texto gigante, vinheta, som, grande plano); modelos: `2026-12-19/cena.json` e `2026-12-21/cena.json`
  - Nova fórmula (aprovada pelo David, teste de 11 a 31/01/2027): uma história em vez de uma lição. O problema já a acontecer, a personagem enterra-se, uma reviravolta, um só conselho do Tabi e um fim com graça; modelos: `2027-01-12`, `2027-01-14` e `2027-01-16`
  - Fim próprio para o YouTube: campo `fim_youtube` (cena.json e telemovel.json), que grava também `short-youtube.mp4`
  - Primeira fala (regra aprovada pelo David, 27/12/2026): começar pela frase mais intrigante do Reel, o problema já a acontecer, e nunca pela resposta. O contexto vem na 2.ª fala. O som do gancho entra logo no primeiro segundo
  - `python3 tools/fim_youtube.py reel.mp4 short.mp4` : versão YouTube de um Reel, com o botão final «Subscreve o canal» em vez de «Segue @ia.no.dia.a.dia» (pedido do David, 27/12/2026). O Reel do Instagram não muda; usar em todos os Shorts tirados de um Reel
  - `python3 tools/intro.py` : intro de 2,6 s dos vídeos longos do YouTube, depois do gancho (aprovada pelo David a 25/12/2026). Reels e Shorts ficam sem intro, logótipo ou assinatura
- `youtube/` : serie semanal «Historia da IA» (ver `youtube/SERIE.md`): episodio 16:9 + miniatura + teaser com voz
  - `python3 tools/youtube.py youtube/epNN-tema/episodio.json`
  - `python3 tools/episodio3d.py youtube/epNN-tema/episodio.json [stills]` : episodio em 3D estilo desenho animado (formato conversa, ver `youtube/SERIE.md`)
  - série «IA à prova» (perguntas testadas a sério): `youtube/PROVA.md`
  - voz off PT-PT: `tools/voz.py` (requer `pip install piper-tts`; modelo em `tools/voice/`, voz "tugao", dados CC0)
- `tools/yt-skills/` : skills YouTube (yt-script, yt-shorts, yt-retention, yt-edit), ver o README da pasta
- `.claude/skills/` : skills de cinema, em inglês, copiadas de https://github.com/AustinZ21/cinematic-skills (commit 0e5b3fe, licença MIT), a pedido do David (24/12/2026)
  - `shot-director` : planear, escrever e rever planos e movimentos de câmara (só texto, sem dependências)
  - `still-to-film` : transformar imagens fixas em vídeo com profundidade (requer PyTorch, Transformers, SciPy, OpenCV, FFmpeg e Node). ATENÇÃO: o modelo de profundidade por omissão (Depth Anything V2 Large) tem licença não comercial
  - `controlo-voz` : skill própria, em português; compara a voz de um vídeo com o guião e mede a velocidade (requer faster-whisper e FFmpeg)
- `TEMAS.md` : historico dos temas publicados, para nao repetir

## YouTube: skills obrigatórias (pedido do David, 23/12/2026)

Tudo o que vai para o YouTube (episódios «História da IA», Shorts dos Reels, Shorts tirados dos episódios) é feito SEMPRE com as
skills de `tools/yt-skills/` (ler o README da pasta e os SKILL.md antes de escrever):
- **yt-script** em cada guião e cada abertura: 5 aberturas com as fórmulas de `hooks.json`, as 2 melhores pelos 5 critérios
  (especificidade, «tu» nas 6 primeiras palavras, o que se perde, curiosidade, 9 a 24 palavras faladas), fica a mais forte.
  O `hookscore.py` só lê inglês: usar os critérios, não a nota. Nos primeiros 2 s, o texto no ecrã (gancho) usa palavras
  diferentes da fala. Título do Short = a pergunta que se escreve na pesquisa e que os primeiros 2 s confirmam.
- **yt-shorts** depois de cada episódio: candidatos no `episodio.json` (`shorts_candidatos`) e o melhor refeito em vertical 3D.
- **yt-retention** sempre que houver uma exportação em `youtube/retencao/` (resultado no mini-balanço de quarta-feira).
- **yt-edit** para verificar pausas e repetições nas legendas de cada episódio antes de programar.

## Fluxo

1. Uma branch `conteudo/<datas>` com os novos dias, aberta como pull request.
2. As publicacoes do Buffer apontam para os ficheiros pelo SHA do commit, por isso continuam validas
   depois do merge. Fazer o merge com **merge commit** (nao squash) e nao apagar o historico.

Nao colocar aqui nada que nao seja para publicar: o repositorio e publico.
