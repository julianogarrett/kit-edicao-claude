---
name: decupagem
description: Decupagem dos brutos de qualquer cliente no Premiere - tira os retakes, falsos começos e conversa de bastidor, deixa todo o conteúdo, corta em cima da palavra sem respiro e entrega direto numa sequência nova na timeline. O estilo de cada cliente fica num perfil. Use sempre que o pedido envolver decupar, decupagem, "corta os retakes", "tira os erros", bruto sem decupar, vídeo novo que chegou só com os brutos, ou quando outra skill precisar da fala decupada, mesmo que o usuário não cite esta skill. Também compara a decupagem do Claude com a versão que o editor ajustou, para aprender.
---

# Decupagem

Carregue junto a **premiere-base** (Bridge, ExtendScript, armadilhas). Fale em português, de forma informal.

A decupagem é a primeira etapa de todo vídeo que chega só com bruto. Ela é parecida em todo cliente; o estilo de edição vem depois. Por isso esta skill é chamada pelas outras.

| Arquivo | Conteúdo |
|---|---|
| `references/tecnica.md` | **Onde** corta: palavra, respiro, pausas, fps, áudio separado, montagem na timeline. Vale para todos |
| `references/perfis/` | **O que fica**, por cliente e formato. Comece pelo `padrao.md`; crie `<cliente>.md` depois da primeira correção do editor |
| `references/aprendizado.md` | **Leia primeiro.** Regras do editor, correções e pares para treinar |
| `scripts/decupagem.py` | `transcrever`, `texto`, `cortar`, `tirar`, `conferir`, `jsx`, `comparar` |

Script: `python3 ~/.claude/skills/decupagem/scripts/decupagem.py <comando> ...`

Precisa de: macOS 26+ (transcrição da Apple em `~/.local/bin/fala`), ffmpeg/ffprobe em `~/.local/bin` (o instalador do kit deixa tudo pronto).

## Regras

- **Tirar os retakes e deixar todo o conteúdo.** O editor assiste, ajusta, e a skill melhora a partir do ajuste dele. Só corte conteúdo quando o perfil do cliente mandar.
- **Sem aprovação de texto antes.** Decida os índices sozinho e entregue direto na timeline. É mais rápido o editor ver lá.
- **Sempre numa sequência nova** (`<nome>_decupagem_Claude`), nunca por cima de uma que o editor já mexeu. Depois que ele mexe, a V1/A1 é dele.
- **Vídeo que chega só com bruto:** a decupagem é a primeira etapa. Se o editor já decupou, não refaça.

## Fluxo

Pasta de trabalho por bruto: `<projeto>/99. Temp/decupagem/<nome>/`. Brutos sempre numa pasta local do projeto (`01. Brutos`); nunca importe direto de pasta sincronizada do Drive.

1. **Ler** `aprendizado.md` e o perfil.
2. **Transcrever** cada bruto: `decupagem.py transcrever BRUTO PASTA`. Grava o fps do bruto no `info.json`.
3. **Ler o texto** (`decupagem.py texto PASTA`) de **todos os brutos em ordem**, procurando retake dentro do bruto e **entre brutos** (fim de um refeito no começo do seguinte).
4. **Decidir os índices** que ficam pelo perfil e **cortar**: `decupagem.py cortar PASTA "7-30,50-127,..."`. Guarde os índices em `PASTA/manter.txt`.
5. **Conferir**: `decupagem.py conferir PASTA`. Procure frase repetida e palavra cortada; tire com `decupagem.py tirar PASTA "41.36-43.14,..."` e repita até ficar limpo.
6. **Montar** na sequência nova: `create_sequence_from_clips` com o bruto (pega fps e resolução dele), depois `decupagem.py jsx SEQ_ID saida.jsx PASTA1:"Item1" PASTA2:"Item2"` e `execute_extendscript`. Vão entre vídeos com `DECUP_VAO` (s). Detalhes em `tecnica.md`.
7. **Conferir na timeline**: dump de V1/A1, todo clipe no frame planejado, sem lasca de 1 frame. Opcional: `edicao-base/scripts/checar_cortes.py`.
8. **Entregar**: `o_que_tirei.md` na pasta de decupagem (por bruto: minutagem e texto do que saiu), duração final por vídeo, o que o editor precisa ouvir (trechos em dúvida, "corta essa parte" que não foi regravado) e que você não ouviu o áudio. Não salve o projeto sem ele pedir.

## Aprender com o ajuste do editor

Quando ele ajustar a decupagem:
1. Dump da sequência dele (TSV `faixa, start, end, in, nome` em ticks; `premiere-base/scripts/dump_prproj.py` serve sem abrir o Premiere).
2. `decupagem.py comparar PASTA dump.tsv "Item"` para cada bruto: o que ele tirou, o que devolveu, onde (início, fim, meio).
3. Separe **técnico** (respiro, borda, pausa) de **conteúdo** (frase, take, final) e mostre com números.
4. Grave só o que ele aprovar: conteúdo no perfil do cliente, técnico em `tecnica.md`, e uma linha datada em `aprendizado.md`. Com 2–3 vídeos aprovados no mesmo formato, o perfil passa de "em treino" para "aprovado".
