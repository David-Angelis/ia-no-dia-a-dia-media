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

Regras: factos históricos verificáveis (datas, nomes, obras), sem citações inventadas; descrição YouTube com
«Voz sintética» e «Conteúdo criado com a ajuda de IA»; cada episódio termina com o anúncio do seguinte. Na última fala, o Tabi pede: «Se gostaste, deixa um gosto, subscreve o canal e ativa o sino.»

| Ep. | Tema | Estado | Data de publicação |
|---|---|---|---|
| 1 | Podem as máquinas pensar? Ada Lovelace e Alan Turing (1843–1954) | Programado no Buffer (`ep01-turing`, formato conversa) | 2026-12-13 18:00 |
| 2 | 1956: o verão de Dartmouth em que a IA ganhou nome | Programado no Buffer (`ep02-dartmouth`, 3D desenho animado; teaser 2D programado para 20/12 às 19h00 e 19h15) | 2026-12-20 18:00 |
| 3 | 1966: ELIZA, o primeiro chatbot | Programado no Buffer (`ep03-eliza`, refeito em 3D desenho animado; teaser 2D programado para 27/12 às 19h00 e 19h15) | 2026-12-27 18:00 |
| 4 | Os invernos da IA: promessas a mais, dinheiro a menos | Por produzir | |
| 5 | Anos 80: os sistemas especialistas | Por produzir | |
| 6 | 1997: Deep Blue vence Kasparov | Por produzir | |
| 7 | Anos 2000: a internet e a aprendizagem automática | Por produzir | |
| 8 | 2012: ImageNet e a revolução do deep learning | Por produzir | |
| 9 | 2016: AlphaGo e o jogo de Go | Por produzir | |
| 10 | 2017: os Transformers e «Attention Is All You Need» | Por produzir | |
| 11 | 2022: ChatGPT e a IA generativa chegam a toda a gente | Por produzir | |
| 12 | A IA hoje, e o que vem a seguir | Por produzir | |
