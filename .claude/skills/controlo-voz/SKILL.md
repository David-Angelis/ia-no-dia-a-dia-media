---
name: controlo-voz
description: Verifica a voz de um vídeo em português europeu antes de o entregar. Transcreve o áudio, compara com o guião, assinala palavras mal ditas ou engolidas e mede a velocidade de cada fala. Usar depois de gerar ou refazer qualquer Reel, Short ou episódio com voz, ou quando o David diz que a voz está rápida, estranha ou difícil de perceber.
---

# Controlo de voz

## Usar

```bash
python3 -m venv /tmp/voz && /tmp/voz/bin/pip install -q faster-whisper==1.2.1
/tmp/voz/bin/python .claude/skills/controlo-voz/scripts/controlar_voz.py <pasta>/reel.mp4 <pasta>/cena.json
```

- Guião: `cena.json`, `telemovel.json`, `episodio.json`, `reel.json` ou um `.txt` com uma fala por linha.
- `--rapido`: só um modelo. Mais depressa, com mais falsos alarmes. `--json ficheiro`: relatório para outro programa.
- Um Reel de 40 s demora cerca de 45 s em 4 núcleos. A primeira vez descarrega cerca de 5 GB.
- Rede: precisa de `huggingface.co` e `us.aws.cdn.hf.co`. O script desliga o cliente Xet, que usaria outros servidores.

## Ler o resultado

Dois modelos ouvem o vídeo sem conhecer o guião. Uma palavra só é assinalada quando nenhum dos dois a reconhece.

| Estado | Significado | Que fazer |
|---|---|---|
| `OUVIR` | há palavras que nenhum modelo reconheceu | ver primeiro se a palavra é essencial (número, nome, «não», a piada) |
| `RAPIDA` | mais de 7 sílabas por segundo | subir o `ritmo` dessa fala |
| `ok` | tudo reconhecido | nada |

Para corrigir uma fala: subir o `ritmo`, trocar a palavra por outra mais clara, separar com um ponto,
ou acrescentar uma grafia fonética em `PRONUNCIA` (`tools/voz.py`). Voltar a gerar e repetir o controlo.
A síntese varia de uma geração para outra: uma fala boa pode piorar quando é refeita, por isso controlar sempre o vídeo final.

## Referências (26/12/2026)

| Vídeo | Reconhecidas | Sílabas/s (mediana) | Opinião do David |
|---|---|---|---|
| Short de 4 de janeiro | 82/82 | 6,7 | aprovado |
| Short de 5 de janeiro | 73/82 | 6,4 | aprovado |
| Short de 6 de janeiro | 70/79 | 6,1 | aprovado |
| Doze sardinhas, versão 1 | 68/78 | 5,7 | demasiado rápido |
| Doze sardinhas, versão 2 | 63/78 | 5,2 | à espera |

A velocidade sozinha não prevê a opinião do David: a versão que achou rápida é mais lenta do que Shorts que aprovou.
Os 7 são um limite provisório; ajustá-lo quando houver mais opiniões. Juntar aqui cada vídeo sobre o qual ele se pronuncie.

Nas doze sardinhas (versão 2), o David ouviu três falas assinaladas: confirmou o erro numa («Não.» soava a «bom»)
e achou as outras duas claras («São doze passas, filho!» e «Fácil! O rei Dom Sardinho Segundo...»).
Um «Não.» isolado sai mal com esta voz, mesmo mais devagar; «Não existiu.» foi bem transcrito pelos dois modelos.

## Limites

- Não avalia o sotaque, o tom nem a graça. Uma palavra reconhecida pode soar mal: o ouvido do David decide.
- Uma palavra assinalada pode estar bem dita. Nomes inventados ou estrangeiros (Tabi, Sardinho, ChatGPT), falas de uma
  só palavra e efeitos sonoros por cima da voz enganam os modelos.
- A velocidade é aproximada (em geral a menos de 1 sílaba/s do valor real) e fica `?` quando a fala foi mal reconhecida.
- Nunca dizer que a voz foi «ouvida» ou «validada»: dizer que foi transcrita, e que falas convém ouvir.
