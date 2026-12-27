# Série YouTube «História da IA»

Um episódio por semana, ao **domingo às 18h00** (Lisboa), 4 a 6 minutos, formato 16:9, voz off PT-PT (`tools/voz.py`).
No mesmo domingo, o Reel das 19h00 no Instagram é o **teaser com voz** do episódio (`reel.json` com campos `say`, `header`).

Gerar: `python3 tools/youtube.py youtube/epNN-tema/episodio.json` (episodio.mp4, miniatura.png, legendas.srt)
e `python3 tools/reel.py youtube/epNN-tema/reel.json` (renomear reel.mp4 para teaser.mp4).

Voz: títulos de obras e artigos em língua estrangeira NÃO são lidos: aparecem escritos no ecrã (num `point` da cena) e a narração diz apenas «um artigo», «um livro»… Nomes próprios estrangeiros curtos podem ser lidos (ver `PRONUNCIA` em `tools/voz.py`).

Marcar com `[[...]]` os trechos a ler devagar (nomes estrangeiros, títulos de obras, números, frases longas com dados) e usar `[[falado|legenda]]` para anos difíceis (ex.: `[[mil novecentos e cinquenta e quatro|1954]]`). Ver `tools/voz.py`.

Formato conversa (todos os episódios; obrigatório para os episódios novos): o robô Tabi conta a história ao Tiago, com painel ilustrado e balões; abre com uma cena, faz uma pergunta no início e responde-lhe no fim. Gerar com `python3 tools/episodio_anim.py youtube/epNN-tema/episodio.json` (ver formato no topo do ficheiro).

**3D desenho animado (a partir do Ep. 2, obrigatório para os episódios novos):** o mesmo `episodio.json` é gerado em 3D com
`python3 tools/episodio3d.py youtube/epNN-tema/episodio.json stills` (rever /tmp/ep3d_stills/ e a miniatura) e depois sem `stills`
(cerca de 25 minutos para 3,5 minutos de vídeo). Tabi e Tiago são bonecos 3D arredondados com contorno escuro, num estúdio com um
ecrã grande na parede onde aparece o painel; a câmara aproxima-se de quem fala e entra no ecrã nas cenas sem voz. Escreve
episodio.mp4, legendas.srt, miniatura.png (imagem 3D) e a descrição com «Capítulos:». `tools/episodio_anim.py` (2D) fica como alternativa.

**Cenário «futuro» (24/12/2026, usado no Ep. 3, `ep03-eliza-futuro`):** com `"cenario": "futuro"` no
`episodio.json`, o mesmo episódio passa-se numa estação orbital, com ecrã holográfico e hologramas 3D (`tools/anim3d/futuro.js`).
Nos painéis: `"holo"` (globo, computador, flores, sofa, mascara, livro, telefone, arquivo, neve, eliza) e, nos terminais, `"chave"`
(palavras a destacar). Sem o campo, o estúdio habitual não muda.

**Novidades do Ep. 4 (27/12/2026):** `"neve"` (0 a 1, por fala) faz nevar na estação; `"ritmo"` (por fala) abranda a voz de uma só fala; hologramas novos
(`promessa`, `moedas`, `mala`, `relatorio`, `freddy`, `relogio`, `tv`, `luzes`, `sombra`, `torradeira`). Ver o topo de `tools/anim3d/futuro.js`.
Controlar as vozes antes do render (só o áudio) evita refazer 15 minutos de vídeo.

**Intro (aprovada pelo David a 25/12/2026, para os vídeos longos novos das duas séries, «História da IA» e «IA à prova»):** depois do render,
gerar com `python3 tools/intro.py gerar <pasta>` e colar com `python3 tools/intro.py longo ...` entre duas falas, 5 a 10 s depois do início.
Acertar +2,6 s nas legendas e nos capítulos depois do corte. Os vídeos já programados ficam como estão.

**Skills YouTube (OBRIGATÓRIAS em todos os episódios e Shorts a partir de agora, pedido do David; ver `README.md` e `tools/yt-skills/README.md`):**
- Guião com o método yt-script: escrever 5 aberturas com as fórmulas de `tools/yt-skills/yt-script/hooks.json`, guardar as 2 melhores
  pelos 5 critérios (não pela nota do `hookscore.py`, que só lê inglês) e ficar com a mais forte. Os primeiros 15 s confirmam o título,
  abrem a pergunta do episódio e provam que a resposta vem. Entre 0:15 e 0:45, dizer numa frase o que o episódio vai fazer, sem
  apresentação do canal. Cada fala tem um painel ou uma mudança no ecrã. A resposta à pergunta do início é dada de forma explícita.
- Depois do render, aplicar yt-shorts à `legendas.srt`: listar no `episodio.json` (campo `shorts_candidatos`) os 3 a 5 melhores momentos
  (tempo, primeira frase original, nova primeira frase) e produzir o melhor em vertical com `tools/anim3d.py` em
  `youtube/epNN-tema/short-<tema>/cena.json` (só YouTube). Não programar estes Shorts enquanto o David não escolher o horário.
- Se houver uma exportação de retenção em `youtube/retencao/`, correr yt-retention e pôr a maior fuga no mini-balanço de quarta-feira.

Regras: factos históricos verificáveis (datas, nomes, obras), sem citações inventadas; descrição YouTube com
«Voz sintética» e «Conteúdo criado com a ajuda de IA»; cada episódio termina com o anúncio do seguinte. Na última fala, o Tabi pede: «Se gostaste, deixa um gosto, subscreve o canal e ativa o sino.»

| Ep. | Tema | Estado | Data de publicação |
|---|---|---|---|
| 1 | Podem as máquinas pensar? Ada Lovelace e Alan Turing (1843–1954) | Programado no Buffer (`ep01-turing`, formato conversa) | 2026-12-13 18:00 |
| 2 | 1956: o verão de Dartmouth em que a IA ganhou nome | Programado no Buffer (`ep02-dartmouth`, 3D desenho animado; teaser 2D programado para 20/12 às 19h00 e 19h15) | 2026-12-20 18:00 |
| 3 | 1966: ELIZA, o primeiro chatbot | Programado no Buffer (`ep03-eliza-futuro`, versão reescrita no cenário «futuro», escolhida pelo David a 24/12; teaser vertical do mesmo cenário a 27/12 às 19h00 e 19h15). Versão anterior em `ep03-eliza`, não publicada | 2026-12-27 18:00 |
| 4 | Os invernos da IA: promessas a mais, dinheiro a menos | Vídeo feito (`ep04-invernos`, cenário «futuro», com intro), aprovado; agendado no Buffer (YouTube) para 17/01/2027 às 18:00; teaser vertical feito, à espera da aprovação do David | |
| 5 | Anos 80: os sistemas especialistas | Por produzir | |
| 6 | 1997: Deep Blue vence Kasparov | Por produzir | |
| 7 | Anos 2000: a internet e a aprendizagem automática | Por produzir | |
| 8 | 2012: ImageNet e a revolução do deep learning | Por produzir | |
| 9 | 2016: AlphaGo e o jogo de Go | Por produzir | |
| 10 | 2017: os Transformers e «Attention Is All You Need» | Por produzir | |
| 11 | 2022: ChatGPT e a IA generativa chegam a toda a gente | Por produzir | |
| 12 | A IA hoje, e o que vem a seguir | Por produzir | |

Nota (27/12/2026): domingo 03/01/2027 sem episódio longo (Ep. 4 agendado para 17/01 e «IA à prova #1» para 10/01, para não publicar o Ep. 5 antes do Ep. 4); nesse dia, Reels normais às 12h30 e 19h00.
