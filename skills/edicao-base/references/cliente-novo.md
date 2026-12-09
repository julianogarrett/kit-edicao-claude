# Cliente novo (ou formato novo de um cliente)

Use quando não existe skill para aquele cliente ou formato. A meta é acertar o estilo cedo, com pouca rodada, e no fim transformar o que foi aprovado na skill do cliente, como uma skill própria.

## 0. Pasta

Crie a pasta do cliente com uma estrutura fixa (`00. Assets`, `02. Vídeos/<Mês>/<Vídeo>/{00. Projeto, 01. Brutos, 02. Brolls, 03. Renders, 04. Capas, 99. Temp}`, `03. Exports`, `04. Referências`). Referências de edição que ele mandar vão em `04. Referências`; logo, fontes e cores em `00. Assets/Marca`.

## 1. Estudar o bruto

1. `ffprobe` de cada arquivo: resolução, fps, duração, rotação. Edite no fps do bruto, salvo pedido.
2. Transcrição com tempo por palavra (`decupagem.py transcrever` da skill `decupagem`, que usa a transcrição da Apple; o Whisper erra 2–4 s nas pausas longas). Leia o texto inteiro.
3. Um frame por segundo, pequeno (`ffmpeg -i bruto -vf "fps=1,scale=270:-2" frames/%04d.jpg`): onde estão olhos e boca, quanto espaço sobra acima da cabeça, que áreas ficam livres para grafismo e legenda, luz e cor.
4. Retakes: agrupe as tentativas da mesma frase e fique com a **última completa e limpa** (às vezes começo de uma com fim de outra). Falso começo e conversa ("deixa eu fazer de novo") saem. Na dúvida se é retake ou repetição de propósito, deixe e pergunte.

## 2. Estudar as referências (2–4 vídeos que o cliente gosta)

- Folha a 4 quadros por segundo: `ffmpeg -i ref.mp4 -vf "fps=4,scale=180:-2,tile=8x6" ref_folha_%02d.jpg`.
- Ritmo de corte: `ffmpeg -i ref.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null - 2>&1 | grep pts_time` → média de segundos por plano.
- Transcreva o áudio da referência para ver como a legenda acompanha a fala (palavras por legenda, quando entra).
- Para transições, tire mais quadros em volta de cada corte .

## 3. Brief de estilo (uma página, com números) → espere o ok

- **Layout:** rosto cheio, tela dividida (grafismo em cima, pessoa embaixo), cortes para preto, punch-ins.
- **Legenda:** palavras por legenda, fonte, tamanho (% da altura do quadro), posição, caixa alta ou não, cor de destaque, animação.
- **Ritmo:** duração média de plano, a cada quanto o layout muda, quão apertadas as pausas.
- **Efeitos:** zooms, flashes, grão, preto e branco, texto atrás da pessoa, cor.
- **Grafismos:** que tipo e quando entram em relação à fala.
- **Som:** clima da música, risers, impactos, cliques, densidade.
- **Linguagem mais próxima** em `estilos.md`, e o que muda em relação a ela.

Exemplo de linha boa: "um corte a cada 1,4 s; legenda de 2–3 palavras, branca com sombra, 7% da altura, terço de baixo; palavra-chave em amarelo".

## 4. v1

Monte no Premiere pela `premiere-base` (ou em Remotion, se for motion), seguindo o brief. Antes de mostrar: `checar_cortes.py`, área segura, frames dos pontos-chave em folha. Mostre a folha, a lista do que fez e o que não conferiu (o áudio você não ouve).

## 5. Revisões

Como na SKILL.md: versão nova por rodada, só o que foi pedido, cor por versão, CHANGELOG do projeto, nota repetida aplicada em tudo e proposta como regra.

## 6. Virar a skill do cliente

Depois de 2–3 vídeos aprovados, proponha criar a skill (`skill-creator`), no padrão das outras:
- `SKILL.md` com o fluxo e o que é próprio do cliente (descrição com os gatilhos: nome, perfis, formatos);
- `references/padrao.md` medido nos vídeos aprovados (números, cores, fontes, presets, faixas);
- `references/aprendizado.md` com cada nota do cliente e do editor, com data;
- em `~/.claude/skills/<nome>`, com uma linha na tabela de skills do `CLAUDE.md` do projeto.

A partir daí a skill do cliente manda, e esta fica só como conferência.
