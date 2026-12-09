# Técnica: onde corta (vale para todo cliente)

Origem: calibrado em 19 Reels decupados à mão por um editor profissional (ago–out/2026); em teste às cegas, 93–96% das palavras ficaram iguais às dele. Depois usado em documentários, talking heads, YouTube e Reels de vários clientes.

## O corte

- **Em cima da palavra.** O início do clipe fica a ~10–20 ms de onde a palavra ganha corpo. **Respiro não entra**: nem no começo, nem solto entre clipes, nem no meio da frase.
- Respiro: 100–300 ms antes da palavra, de −35 a −50 dB (às vezes forte, até ~−25 dB), ruído sem tom, separado da palavra por um vale de silêncio. Consoante "s"/"f" no começo da palavra também não tem tom, mas é curta (< 0,2 s) e colada na vogal: essa fica.
- **O fim do clipe mantém a cauda da palavra** (mediana +3 ms depois do fim do som). Não apare o fim.
- Pausas: saem 90% das de 0,15–0,25 s e todas acima de 0,35 s. Pausa < 0,12 s fica dentro do clipe. Formato mais solto (talking head calmo) pode deixar micro-pausas até 0,2 s: `DECUP_PAUSA`.
- Clipes com o **arquivo inteiro e in/out** (nunca subclipe), para ele esticar e devolver o que saiu.
- Crossfade Constant Power de 8 frames no A1: é o editor quem aplica (Cmd+Shift+D). Transição de áudio por script não é confiável.

## Transcrição

- Sempre a da Apple (`~/.local/bin/fala`, macOS 26+), pelo `transcrever`. **Não use o Whisper para tempo**: erra 2–4 s nas pausas longas e engole frase repetida (some retake do texto).
- A Apple às vezes não ouve palavra fraca ("que", "e"). Só desconfie se a palavra sumir também do tempo.
- Palavra estranha pode ser palavra esticada ("câncer" era um "com" longo): não tire por isso.

## FPS

- O `transcrever` grava o fps do bruto no `info.json` (ffprobe) e os outros comandos usam ele. `DECUP_FPS` força (aceita `24`, `30`, `23.976`, `29.97`, `24000/1001`). Pasta antiga sem fps no `info.json` cai em 30, como antes.
- **A sequência tem de estar no mesmo fps do bruto**: crie com `create_sequence_from_clips` a partir do bruto. Com sequência em outro fps, os clipes saem fora da grade.
- 23,976 entra direto pelo `jsx`, com os ticks exatos (10.594.584.000 por frame).
- O `jsx` usa `DECUP_VAO` (segundos, padrão 2) entre vídeos na mesma sequência.

## Montar na timeline

1. `create_sequence_from_clips` com o bruto (pega resolução, fps e A1 estéreo).
2. `decupagem.py jsx SEQ_ID saida.jsx PASTA1:"Item1.mp4" PASTA2:"Item2.mp4"` e rode com `execute_extendscript` (`$.evalFile(...); return main();`). Ele limpa V1/A1 **dessa sequência nova** e coloca tudo em frames exatos, com um marcador "(decupagem Claude)" por vídeo.
3. Não use o `add_to_timeline_batch` do Bridge: arredonda os tempos e deixa lascas de 1 frame.
4. Confira com um dump (start/end/in de V1 e A1) que todo clipe bateu com o plano.

## Casos especiais

- **Áudio gravado à parte:** sincronize transcrevendo os dois áudios e casando 4-gramas únicos, depois refine por correlação de envelope (±0,3 s). Decupe no áudio; monte a V1 com a câmera (offset) e a A1 com o arquivo de áudio. Armadilhas do `overwriteClip` com áudio em `premiere-base/references/tecnico.md`.
- **Bruto vertical com metadado de rotação (iPhone):** escala 50% na sequência vertical, não 88,9%.
- **Gravação do Meet (entrevista):** pode vir deitada; confira o frame da timeline, não o do arquivo. Entrevista costuma ficar na íntegra, sem corte de silêncio.
- **Retake entre brutos:** leia o fim de cada bruto junto com o começo do seguinte antes de cortar.

- **2 brutos na mesma sequência:** o `jsx` colocou 1 de 101 clipes fora do lugar (o clipe que devia ir em 168,03 s caiu em 358,17 s, deixando um vão). Depois de montar, sempre ordene V1/A1 por início e procure vão/sobreposição; corrija com `TrackItem.move()` pelo delta em ticks até o fim do clipe anterior.
  Atualização: o `TrackItem.move()` deixou o clipe preto no render e o fim da sequência preso no lugar antigo (seq.end = 263,9 s com clipes até 279,6 s). O que resolveu: remover V1+A1 desse clipe e recolocar com `overwriteClip` (in/out definidos), depois `end` nos dois.
- `DECUP_PAUSA` (s, padrão 0,12) define a menor pausa que vira corte. YouTube mais calmo: `DECUP_PAUSA=0.35`.
- **Bruto 23,976 numa sequência 30 fps (preset vertical):** com `DECUP_FPS=30` o `jsx` monta certo, mas 5 dos 40 clipes ficaram 1 frame curtos (o out cai no frame do bruto 23,976), deixando vão de 1 frame. Depois de montar, procure vão entre clipes vizinhos e estique o `end` do anterior até o `start` do seguinte (V1 e A1).
