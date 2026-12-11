# Voice over sobre cobertura

Dois momentos diferentes:

1. **O VO ainda não existe.** Monte o formato B ("só imagens") com blocos e marcadores. A imagem não pode depender de uma fala que ninguém gravou.
2. **O VO chegou.** Faça uma sequência nova (`<Nome>_v02_vo`) e organize **a partir do VO**.

## 1. Organizar a partir do VO

Quando o pedido é "organiza a partir do voice over":

1. **Decupe o VO.** Tire retakes, respiros longos e falsos começos (a skill `decupagem` serve, mesmo sem imagem). Coloque o VO cortado no **começo** da sequência, na A1, na cor padrão.
2. Logo depois, deixe um **vão de 2 s**.
3. Depois do vão, coloque os **arquivos de B-roll inteiros**, em fila, na cor **Mango** (label 7). Assim o editor arrasta de lá.
4. **Transcreva** o VO (transcrição do Premiere ou Whisper) e marque as palavras que pedem imagem: nomes de lugar, marca, produto, pessoa, número e ação.
5. Para cada palavra marcada, escolha o take e coloque na V2, com o plano **começando 2–4 quadros antes da palavra**.

## 2. Volume

- VO gravado baixo (−31 LUFS, por exemplo) precisa subir (+14 dB) até ficar em ~−16 LUFS. Ganho no clipe, não no mixer.
- O som dos takes sob o VO fica em −15 a −18 dB, e só onde ajuda (aplauso, música ambiente). Sem som do take, a cobertura fica muda e tudo bem.
- Música sob o VO: −28 a −32 LUFS, com duck onde a voz entra, se o editor usa.

## 3. Imagem presa à palavra

Regras completas no formato C da `formatos.md`. Resumo:
- Nome citado aparece: placa real filmada, zoom na placa, ou um selo no estilo da placa.
- Cada lugar mostra a função dele.
- Um assunto não dura mais de 3 s no mesmo ângulo.
- Não use material sem relação só para cobrir. Um vão de 1 s no plano do apresentador (se houver) é melhor que uma imagem errada.

## 4. Legenda (se o pedido incluir)

- Uma linha, ~24–25 caracteres, 2–4 palavras por bloco.
- **Adiante 0,2 s:** a transcrição automática atrasa 0,1–0,26 s em relação à fala.
- A legenda nunca fica por cima de outro texto da tela (título, rótulo, placa). Suba ou esconda nesse trecho.
- Confira palavra por palavra contra o áudio transcrito. Nome próprio sai errado quase sempre.
