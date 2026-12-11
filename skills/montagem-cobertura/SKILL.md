---
name: montagem-cobertura
description: Monta vídeos a partir de takes soltos de cobertura — evento, estande, loja, show, palestra, aula, espaço físico, bastidor, produto — quando NÃO há talking head nem roteiro para seguir. Cobre recap de evento cortado na batida da música, montagem "só imagens" que recebe voice over depois, voice over que chega e precisa de imagem presa à palavra, vídeo institucional observacional (aula, oficina, espaço) com som ambiente ou trilha, lista de momentos com rótulo e frase com takes. Faz inventário dos brutos com folha de contato e avisos (VP9, HDR/HLG, 720p, estourado, mic mudo), detecta BPM, compasso, golpes e drop da música, monta um plano conferido (takes parecidos, trecho que não cabe, vão) e coloca no Premiere pelo MCP Bridge. Use sempre que o pedido envolver recap, resumo do dia, aftermovie, cobertura de evento, "monta com as melhores imagens", "corta na batida", rajada de fotos, vídeo de estande ou loja, "vai ter voice over depois", "organiza os takes a partir do voice over", B-roll de um espaço ou aula sem roteiro, mesmo que o usuário não cite esta skill. Não é para talking head nem para vídeo guiado por fala gravada em quadro (aí é decupagem + skill do cliente).
---

# Montagem de cobertura

Vídeo feito de takes soltos, sem alguém falando pra câmera e sem roteiro: quem conduz é **a música**, **um voice over** (às vezes chega depois) ou **a própria ação** filmada. A qualidade vem de três coisas, nesta ordem: **escolher bem** (impacto, nitidez, variedade), **cortar no tempo certo** (batida real ou palavra) e **conferir antes de mostrar** (nada parecido seguido, nada que não cabe, nada estourado).

Skills irmãs: `premiere-base` (como mexer no Premiere: **carregue junto**, é obrigatória), `edicao-base` (modo de trabalho, área segura, som, entrega), `decupagem` (quando o voice over chega com retakes). Skill de cliente, se existir, manda sobre esta.

| Arquivo | Quando ler |
|---|---|
| `references/formatos.md` | **Sempre**, no começo: os 6 formatos com números medidos em entregas aprovadas (duração, plano médio, estrutura, som) |
| `references/escolher-takes.md` | Antes de escolher qualquer take: o que é plano bom, impacto, variedade, fontes proibidas |
| `references/musica-e-batida.md` | Formato com música: escolher a faixa, achar a batida certa, padrão de cortes, drop, rajada de fotos, fim |
| `references/voice-over.md` | Quando há locução (antes, depois ou "organiza a partir do VO") |
| `references/premiere.md` | Na hora de montar: sequência, escalas, áudio dos takes, faixas trancadas, armadilhas do Bridge |
| `references/cor-e-acabamento.md` | Clipe estourado ou escuro, texto, legenda, cartela, fade final, entrega |
| `references/aprendizado.md` | Regras que nasceram de correção do editor. **Leia inteiro antes da v1.** Grave aqui o que ele aprovar como regra |

| Script (`scripts/`) | O que faz |
|---|---|
| `inventario.py varrer PASTA --saida DIR` | CSV de todos os takes (duração, orientação, rotação, codec, HLG, data, áudio dB, brilho, % estourado, nitidez, **avisos**) + folhas de contato com 4–8 quadros por arquivo |
| `inventario.py tira ARQ --de 10 --ate 30` | Um quadro a cada 0,5 s de um trecho: é assim que se acha o in-point exato |
| `medir_ritmo.py VIDEO --folha f.jpg` | Ritmo de uma referência ou de um export: cortes, plano médio/mediano, cortes por 10 s, LUFS, folha com 1 quadro por plano |
| `batidas.py MUSICA --saida b.json` | BPM (testa dobros e metades contra os golpes reais), primeira batida, o "1" de cada compasso, golpes de bumbo/caixa, energia por compasso (intro, respiro, **DROP**), confiança; `--cortes` gera os pontos de corte por trecho; `--rajada` divide um compasso em fotos de N quadros; `--clique` grava a música com clique para conferir no ouvido |
| `plano.py montar/conferir/folha/jsx` | O plano de montagem (`plano.json`): preenche os cortes com os takes em ordem, confere se cada trecho cabe no arquivo, vãos e lascas, gera a folha do plano e o config do Premiere |
| `similares.py plano.json` | Acusa planos parecidos a até 4 posições, o mesmo take reaproveitado e arquivo repetido 3+ vezes |
| `colocar_plano.jsx` | Coloca o plano no Premiere (item achado pelo caminho, in/out, escala, áudio dos takes tirado só na janela, faixas de música trancadas, marcadores) e confere a faixa |

Chame pelo caminho completo: `python3 ~/.claude/skills/montagem-cobertura/scripts/<script>`. Tudo é Python puro + ffmpeg (sem numpy). ffmpeg/ffprobe em `~/.local/bin` ou no PATH.

## 0. Antes de mexer

1. **Modo** (regra da `edicao-base`): qualidade, meio-termo ou velocidade. Deixou rodando e saiu = qualidade.
2. **Leia o pedido e separe**: formato (`formatos.md`), duração alvo, vertical ou horizontal, o que conduz (música / VO / ação), quantos blocos e qual é o **mais importante** (ele fica maior), referência (um vídeo anterior "igual ao da X"). Se o editor falou "igual ao outro", **meça o outro** com `medir_ritmo.py` antes de tudo: o número dele vence o desta skill.
3. Pedido sem duração: use a do formato. Sem música escolhida: proponha 3–4 opções (`musica-e-batida.md`), não monte em cima de faixa que ele não ouviu se ele estiver disponível.

## 1. Inventário (nunca pule)

```bash
python3 ~/.claude/skills/montagem-cobertura/scripts/inventario.py varrer "<pasta dos brutos>" --saida "<leva>/99. Temp/inventario"
```

- Olhe **todas** as folhas. Uma miniatura só engana (clipe que começa no chão e depois mostra o palco): a folha tem 4–8 quadros por arquivo por isso.
- Resolva os avisos **antes** de importar: VP9/AV1 → converta para H.264 (`ffmpeg -i x.mp4 -c:v libx264 -crf 16 -preset slow -c:a aac x_h264.mp4`) e mova o original para o `99. Temp`; HLG → anote (a sequência nunca nasce desse clipe); 0_BYTES → download falhou; WEBP_COMO_JPG → converta; ESTOURADO → plano de cor (`cor-e-acabamento.md`).
- Ordem cronológica: use `gravado_em`, mas **confirme pelo conteúdo** (relógio de câmera e de celular não batem).
- Muita mídia (100+ arquivos): rode por pasta e anote no CSV uma coluna sua de "nota" (o que é, nota 1–3).

## 2. Estrutura antes dos takes

Escreva em 5–10 linhas, no `99. Temp/estrutura.md`: blocos na ordem, duração de cada um, o que abre, o que fecha, onde entra a rajada (se houver), onde fica o respiro. Regras:

- **Recap de evento**: pesquise o que foi destaque (programação oficial, atrações principais). **A estrela do dia aparece, e aparece mais.** Ordem cronológica quando ele pedir; senão, agrupe por tema/atração ("deixa tudo do mesmo artista junto").
- **Estande/loja/produto**: por bloco, **fachada ou placa primeiro** (onde estamos), depois produtos em close (o que tem). ~20 s por bloco se ele não disse.
- **Espaço/instituição**: cada lugar citado mostra **a função do lugar** (sala de arte = gente pintando; sala de conversa = roda de conversa), não só a porta.
- Fecha em algo forte: a atração principal, o plano mais aberto, a cartela final ou a foto que ele pediu.

## 3. Escolher os takes

Leia `escolher-takes.md`. Resumo do que mais derrubou montagem:
- **Impacto > gente parada.** Convidado entrando, plateia reagindo, cosplay, telão, logo animado, mão fazendo a coisa. Gente parada no palco, entrevista sentada e corredor vazio saem primeiro.
- **Nada parecido seguido** (mesmo palco, mesmo ângulo, mesma cor dominante, mesma pessoa). Foi a nota mais repetida.
- **Só material cru e da fonte certa**: sem marca d'água, sem tarja, sem sticker, sem reel já editado com efeito/SFX, sem logo de outro veículo. Mesmo recortando.
- Nítido, sem tremida, sem foco correndo, sem flash/transição no meio, sem tela branca, sem cabeça tampando.
- Para cada take escolhido, ache o in-point exato com `inventario.py tira` e escreva no `takes.csv` (`arquivo,in,escala,bloco,nota`, caminho completo).

## 4. Tempo: música, voz ou ação

- **Música** → `musica-e-batida.md`. `batidas.py` com `--clique`, confira a confiança (≥ 60%) e o BPM contra a ficha da música. Padrão aprovado: maioria a cada batida, alguns de 2 batidas para respirar, 2 batidas antes do drop e 1 no drop, um plano mais longo no respiro, 1 rajada de fotos (5 quadros por foto) **no máximo**, ou nenhuma se ele pedir "só takes".
- **Voice over** → `voice-over.md`. Imagem presa à palavra que ela ilustra; nome citado aparece na tela (placa real primeiro).
- **Ação** (institucional sem fala) → planos longos com a ação inteira (a figura se formando, o vaso subindo). Corte quando a ação termina, não por relógio.
- **Só imagens, VO depois** → planos de 1,4–2,5 s (meça a referência narrada dele), em blocos com marcador, áudio da câmera fora (faixas livres para a locução).

## 5. Plano → conferência → mostrar

```bash
S=~/.claude/skills/montagem-cobertura/scripts
python3 $S/batidas.py musica.wav --saida b.json --cortes "0-12.6:2, 12.6-fim:1" --rajada 24 --clique conferir_batida.wav
python3 $S/plano.py montar --takes takes.csv --batidas b.json --fotos fotos.csv --saida plano.json --sequencia Nome_v01 --faixa 2 --escala 50
python3 $S/plano.py conferir plano.json
python3 $S/similares.py plano.json --folha pares.jpg
python3 $S/plano.py folha plano.json --saida plano.jpg
```

Corrija até `conferir` dar OK e `similares` não acusar PARECIDO sem motivo. Sem música, use `--duracoes "2.5,2.0,1.8,..."` no lugar de `--batidas`. **Mostre a folha do plano** ao editor antes do Premiere quando ele estiver disponível (ele trabalha em etapas); se ele saiu, siga e mostre no fim.

## 6. Premiere

Leia `premiere.md`. Em resumo: sequência nova copiando uma existente do mesmo formato ou pelo preset vertical Rec.709 (**nunca** criada a partir de clipe de iPhone HLG); bin por origem; `plano.py jsx` → `importar()` → (esperar) → `colocar()` → `conferir()`; um `execute_extendscript` por vez; música intocada (faixa trancada); depois exporte um quadro de cada plano e monte a folha final. **Não salve o projeto** sem ele pedir.

## 7. Antes de entregar

- `medir_ritmo.py` no export (ou na prévia): plano médio bate com o formato/referência? cortes caem na batida?
- `similares.py` de novo na versão final; folha final com 1 quadro por plano.
- Cor: nada estourado ao lado de clipe normal.
- Diga o que **não** conferiu: você não ouve — a batida foi validada por análise (mande o `--clique`), a mixagem e o fim da música precisam do ouvido dele.
- Versão nova = sequência nova (`Nome_v02`), backup antes de etapa grande (`Nome_BACKUP_antes_<etapa>`), nunca mexer numa sequência que ele editou sem pedir. Pedido de ajuste mexe **só** no ponto pedido.

Quando o editor corrigir algo e disser que é regra, grave em `references/aprendizado.md` (data, a nota nas palavras dele, a regra) e, se mudar um número, atualize `formatos.md`.
