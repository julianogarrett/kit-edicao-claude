---
name: edicao-base
description: Método editorial comum para qualquer vídeo de cliente, e o roteiro para começar um cliente NOVO sem skill própria — estudar bruto e referências com números, brief de estilo aprovado, v1, revisões numeradas com cor por versão e, depois de 2–3 vídeos aprovados, virar a skill do cliente. Também guarda as regras que valem para todos: área segura do vertical (Reels, TikTok, Shorts), checagem de corte (palavra comida, pausa morta, retake que escapou) com scripts/checar_cortes.py, sound design e níveis, e entrega para redes. Use sempre que o pedido envolver um cliente novo, "edita esse vídeo no estilo dessas referências", um formato que nenhuma skill de cliente cobre, conferir cortes de fala, legenda ou texto em vídeo vertical, níveis de SFX e música, ou entrega para Instagram/TikTok/Shorts, mesmo que o usuário não cite esta skill. A premiere-base continua sendo a base técnica do Premiere; se existir skill do cliente, ela manda.
---

# Edição base: método e regras comuns

Esta skill é o **como editar** que vale para todo cliente. A `premiere-base` é o **como mexer no Premiere** e é obrigatória em todo trabalho no Premiere. Uma skill de cliente (quando existir) é o **padrão daquele cliente**.

**Precedência:** skill do cliente > premiere-base > esta. Se um número daqui bate de frente com o que a skill do cliente diz, vale o do cliente.

| Arquivo | Conteúdo |
|---|---|
| `references/cliente-novo.md` | Do primeiro bruto até a skill do cliente: estudar bruto e referências, brief de estilo, v1, revisões, virar skill |
| `references/estilos.md` | Linguagens de vídeo que já funcionam (talking head cheio, tela dividida educacional, cinematográfico, documental) e o menu de efeitos |
| `references/som.md` | Camadas de sound design, regras e níveis de referência |
| `scripts/checar_cortes.py` | Palavra comida no corte, pausas mortas e retake que escapou, a partir do dump do Premiere ou do `cortes.json` da decupagem |

## 0. Antes de qualquer edição: qualidade, meio-termo ou velocidade

Todo pedido de edição começa com **uma pergunta**, antes de mexer em qualquer coisa:

> Quer **qualidade** (demora mais e gasta mais crédito), **meio-termo** ou **velocidade** (continua bom, mas mais direto)?

Se ele não disser, use **meio-termo**. Se já disse no pedido, não pergunte de novo.

| Modo | Como trabalhar |
|---|---|
| **Qualidade** | Um vídeo por vez, do começo ao fim. Leia a transcrição inteira e escolha cada imagem e cada texto pela frase, não pela palavra solta. Confira o vídeo **inteiro** em frames antes de passar para o próximo. |
| **Meio-termo** | Mesmo método, com a conferência por blocos (começo, cada troca de assunto, fim) e os trechos de risco (textos longos, citações). |
| **Velocidade** | Corta-se o tempo de pesquisa (menos alternativas por imagem), nunca a conferência dos textos e da abertura. |

**Deixou rodando e foi dormir = qualidade, sempre.** Nunca corra para terminar vários vídeos de uma vez: montar rápido demais gera dezenas de notas de revisão (abertura errada, imagem que não bate com a fala, troca de imagem a cada 1 s, texto saindo da tela).

## 1. Cliente novo ou formato novo

Sem skill do cliente para aquele formato, siga `references/cliente-novo.md`. Em resumo: estude o bruto e 2–4 referências **com números** ("um corte a cada 1,4 s", "legenda de 2–3 palavras, branca, no terço de baixo"), escreva um brief de estilo de uma página, **espere o ok**, faça a v1 e revise por versões. Depois de 2–3 vídeos aprovados, o que ficou combinado vira a skill do cliente (`skill-creator`).

## 2. Cortes de fala

**Corte exatamente na primeira palavra e tire o respiro**, não só o silêncio. A decupagem em si é da skill `decupagem`; aqui fica a conferência:

```
python3 ~/.claude/skills/edicao-base/scripts/checar_cortes.py --dump dump.tsv --midia "<projeto>/01. Brutos" "<projeto>/99. Temp/checagem"
python3 ~/.claude/skills/edicao-base/scripts/checar_cortes.py --cortes cortes.json --bruto BRUTO.MOV --palavras palavras.json --fps 24 <pasta>
```

- **Palavra comida:** o corte cai dentro de uma palavra (pelos tempos da transcrição da Apple) e tem voz no corte e logo fora dele.
- **Pausa morta:** silêncio acima de 0,45 s no áudio montado.
- **Retake que escapou:** monta o áudio cortado, transcreve de novo e marca palavra dobrada e trecho de 4+ palavras repetido em menos de 15 s. Repetição de propósito ("por isso que… por isso que…") também aparece: leia e decida.
- O `--fps` tem de ser o fps em que o `cortes.json` foi escrito (a `decupagem.py` grava o fps do bruto no `info.json`). Sinal de fps errado: pausas de vários segundos e texto montado sem sentido.
- O script avisa; quem decide é você olhando a forma de onda e, no fim, o ouvido do editor. Diga sempre que não ouviu.

Jump cut no mesmo plano é normal em vídeo curto. Para parecer intencional: punch-in (escala +8–15%) em cortes alternados, ou um flash numa troca de assunto.

## 3. Área segura do vertical (1080 × 1920)

A interface do Instagram, TikTok e Shorts cobre partes da tela. Nenhum texto, legenda ou informação importante:
- nos **200 px de cima** (nome da conta, fechar);
- nos **350 px de baixo** (legenda do post, botões);
- nos **140 px da direita** (curtir, comentar, compartilhar).

Em sequência 4K vertical (2160 × 3840), dobre: 400 / 700 / 280 px. Legenda **nunca em cima dos olhos ou da boca**: embaixo do queixo no rosto cheio; na tela dividida, na linha entre as metades. Confira com um frame exportado e um retângulo da área segura por cima.

## 4. O que está na tela bate com o que é dito

- Todo grafismo, rótulo, destaque e B-roll entra **na palavra** que ele ilustra, não um segundo antes.
- Rótulo usa as palavras de quem fala. Não invente texto que ninguém disse.
- Uma ideia na tela por vez. Se a fala já passou, o grafismo sai.

## 5. Movimento e efeitos (padrão geral; o cliente pode mudar)

- Texto e grafismo entram com fade + desfoque no lugar; nada de pop de escala quicando. Começa rápido e assenta devagar.
- **A direção não volta:** nada de zoom in e logo zoom out no mesmo assunto.
- **Flash só em transição** (troca de layout ou de tela), nunca no meio de um plano. Poucos.
- Abertura que funciona: começa em ~120% sob um flash branco e assenta em 100% em 1–1,5 s.
- Menu completo em `references/estilos.md`.

## 6. Som

Camadas, regras e níveis em `references/som.md`. O essencial: o som fica **embaixo da voz**; whoosh só em movimento de verdade (nunca em corte seco); o mesmo arquivo não toca duas vezes em 2 s; cada corte ganha um riser diferente; mantenha a lista de SFX (arquivo, tempo, nível, por quê).

## 7. Versões e revisões

- Cada rodada de ajustes é uma versão nova (`v01`, `v02`…); nunca sobrescreva. No Premiere, duplique a sequência (`Nome_v02`).
- **Mude só o que foi pedido.** O que mais você notou vai como sugestão, sem fazer.
- **Cor por versão:** o que entrou ou mudou nesta versão recebe uma label que ainda não foi usada, e você diz qual ("o que mudei na v03 está em Mango"). A label é definida no item do projeto **antes** de colocar.
- Registro curto em `99. Temp/CHANGELOG.md` do projeto: versão, data, o que mudou, a cor.
- **Nota repetida:** quando o editor dá a mesma nota duas vezes, aplique em todo lugar onde ela vale e proponha gravar como regra na skill (`references/aprendizado.md`).
- Antes de mostrar: palavra comida, pausa longa, grafismo fora da palavra, texto fora da área segura, SFX repetido, whoosh em corte seco, flash no meio de plano.

## 8. Entrega para redes

- Vertical: 1080 × 1920, 30 fps, H.264 (CRF ~16, `-preset slow`, yuv420p), AAC 48 kHz 256 kbps, `-movflags +faststart`.
- Mix final perto de **−14 LUFS integrado**, true peak −1 dB (confira com `ffmpeg -i out.mp4 -af loudnorm=print_format=summary -f null -`).
- Antes de mandar: `ffprobe` (duração, vídeo e áudio presentes), folha de contato (`ffmpeg -i out.mp4 -vf "fps=1,scale=180:-2,tile=8x4" folha.jpg`) e, se houve corte de fala, `checar_cortes.py` mais uma vez.
- Nome do arquivo sem acento e sem espaço estranho.
