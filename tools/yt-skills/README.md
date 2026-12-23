# Skills YouTube (yt-script, yt-shorts, yt-retention, yt-edit)

Copiadas de https://github.com/Jakeschincariol/youtube-agent-skill (licença MIT, ver LICENSE), a pedido do David (23/12/2026).
Cada pasta tem o SKILL.md original (em inglês) e os scripts, que correm localmente sem rede.

Como as usamos neste projeto:

- **yt-script** (`yt-script/hookscore.py`, `yt-script/hooks.json`): método para os episódios «História da IA» e para as aberturas
  dos Reels. ATENÇÃO: o `hookscore.py` só reconhece palavras inglesas (you, why, lose...): com ganchos em português dá notas
  baixas mesmo a ganchos bons. Usar as 21 fórmulas de `hooks.json` e os 5 critérios como lista de verificação manual
  (especificidade, «tu» nas primeiras 6 palavras, o que se perde, curiosidade sem se responder a si próprio, 9 a 24 palavras),
  não a nota.
- **yt-shorts**: escolher, na transcrição (`legendas.srt`) de cada episódio, os momentos de 20 a 55 s que vivem sozinhos
  (começam numa ideia completa, têm uma viragem, acabam numa frase). Cada Short tem uma primeira frase NOVA, um texto no ecrã
  diferente da fala e um ponto de loop. Como o episódio é 16:9, o Short é refeito em vertical com `tools/anim3d.py`
  (Tabi e Tiago, mesmas falas, factos do episódio). Modelo: `youtube/ep03-eliza/short-secretaria/cena.json`.
- **yt-retention** (`yt-retention/retention.py`): quando o David puser em `youtube/retencao/` a exportação «Audience retention»
  do YouTube Studio (vídeo > Analytics > Engagement > gráfico de retenção > descarregar), correr
  `python3 tools/yt-skills/yt-retention/retention.py youtube/retencao/<ficheiro>.csv --duration <segundos> --transcript <legendas.srt>`
  e dizer a maior fuga e UMA mudança. O Buffer não dá a curva de retenção.
- **yt-edit** (`yt-edit/deadair.py`): verificar pausas longas e repetições numa transcrição (também é usado pelo yt-retention).
