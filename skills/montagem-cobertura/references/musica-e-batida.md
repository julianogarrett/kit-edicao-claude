# Música e batida

## 1. Achar a batida certa (o erro mais caro)

O erro clássico: tomar o **intervalo entre golpes** pelo andamento. Um hip-hop de 80 BPM tem golpes a cada ~0,56 s (106 "BPM"), e cortar ali fica fora do pulso o vídeo inteiro. Já aconteceu duas vezes antes de virar regra.

Use `batidas.py` e leia a saída:

```bash
python3 scripts/batidas.py musica.wav --json batidas.json --clique clique.wav
```

- **Confiança abaixo de 60%:** não confie. Ouça o `clique.wav` (a música com clique por cima: agudo no "1" de cada compasso). Se o clique não casar, passe `--bpm` à mão: conte 8 batidas e divida o tempo.
- **Faixa típica:** hip-hop e trap de recap ficam entre **70–100 BPM**. Se sair 140–180, provavelmente é o dobro: tente `--bpm` com a metade.
- **Primeira batida:** a saída mostra `primeira batida = X s`. O plano começa ali, e o script move o resto do plano para casar (`musica_in` = o in-point da música).
- O **DROP** marcado é onde a energia sobe forte. Confira ouvindo: o script mede energia, não sabe o que é um drop.

Sem conseguir ouvir (você não ouve áudio), diga na entrega: "batida detectada com X% de confiança, conferida só por medida".

## 2. Onde cortar

Regras que funcionaram em recaps aprovados:

| Trecho da música | Duração do plano |
|---|---|
| Intro (antes de entrar a batida cheia) | 2 batidas, ou o compasso inteiro (abertura de 1,5–3 s) |
| Corpo | **1 batida** na maioria; 2 batidas a cada 4–6 planos para respirar |
| Subida antes do drop | 2 batidas |
| Drop | 1 batida, ou meia batida por 1 compasso |
| Respiro / quebra | plano longo (plateia, aberto), 1 compasso ou mais |
| Final | 1–2 compassos, depois fade ou cartela |

- **Todo corte cai num golpe real.** O `batidas.py` encaixa a grade no golpe mais próximo (até 45 ms), e o plano já sai encaixado no quadro (`--fps`).
- **Rajada** (`--rajada T`): um compasso inteiro, do "1" ao "1" seguinte, com 5 quadros por foto. No máximo 1–2 por vídeo.
- Use `--cortes` para escrever o desenho por trecho: `"0-6.1:2, 6.1-13.1:1, 13.1-16.2:0.5, 16.2-fim:1"` (tempo em segundos : batidas por plano).

## 3. Mexer na música

- **Nunca** corte nem mexa dentro do clipe de música que o editor entregou (pode ser remix ou corte dele). Trave as faixas de música antes de colocar qualquer coisa (`CFG.travar` no `colocar_plano.jsx`) e confira no fim que ficaram intactas.
- Se for você quem escolhe a música:
  - o vídeo termina num fim de frase musical (fim de compasso de 4 ou 8), não no meio;
  - para encurtar, corte num "1" de compasso e emende noutro "1" com um crossfade de 2–4 quadros, numa cópia da faixa;
  - para fechar, fade-out de 1–2 s alinhado com o fade pro preto da imagem.
- **Origem:** a biblioteca licenciada do editor (ou do cliente). Sem ela, use trilha em domínio público (Wikimedia Commons, conferindo a licença da *gravação*, não só da obra), como Vivaldi, Bach ou Satie para institucional. Diga sempre nome do arquivo, bin, faixa e tempo.
- **Música mais tocada nos Reels** é melhor que a "correta" para o tema: quando o cliente pede "mais usada em Reels", troque o clássico obscuro pelo conhecido.

## 4. Níveis

| Situação | Nível |
|---|---|
| Recap só com música (master) | o do editor. Se você mixar, −14 LUFS e true peak −1 dB |
| Trilha sob som ambiente ou observacional | −20 LUFS |
| Trilha sob voz | −28 a −32 LUFS (a voz ~−16) |
| Som dos takes sob a voz | −15 a −18 dB no clipe |

Meça com `medir_ritmo.py` (que já dá LUFS e true peak) ou com `ffmpeg -af ebur128` no render.
