# Cor e acabamento

## 1. Cor

Não é *grading*: é deixar a cobertura de várias câmeras com cara de uma só, e salvar o que veio estourado.

### Clipe estourado (palco, telão, luz de evento)

Receita do Lumetri que funcionou (Básico):

| Controle | Valor |
|---|---|
| Exposição | −0,6 |
| Contraste | +25 |
| Realces | −35 |
| Sombras | −10 |
| Brancos | −30 |
| Pretos | −30 |
| Saturação | 135 |

- Aplique no **cartão inteiro** (todos os takes da mesma câmera e da mesma luz), não num plano só: senão o vizinho fica diferente.
- **Meça antes e depois**: o brilho médio e o % de pixels ≥ 250 (o `inventario.py` dá os dois). Se o estourado continua acima de ~12% depois da correção, o branco já foi perdido: descarte ou use bem curto.

### Clipe escuro

Exposição +0,5 a +1,0, sombras +15, pretos −5 para não lavar. Se aparecer muito ruído, prefira deixar um pouco escuro.

### HLG / HDR (iPhone)

- Numa sequência Rec.709, o Premiere converte. Confira o quadro: se sair lavado, em *Interpretar mídia*, troque o espaço de cor para Rec.2100 HLG com tone mapping.
- **Nunca** crie a sequência a partir desse clipe.
- Remotion e outros renders em ProRes: `--color-space=bt709`, ou o gráfico entra com cor diferente.

### LUT

Só se o editor usar uma. Senão, Lumetri básico e pronto.

## 2. Texto na tela

- **Sem título no Premiere** se o cliente põe o título no app de postagem. Pergunte uma vez e anote.
- Formatos com texto (D, E, F da `formatos.md`):
  - **Headline fixa** no topo, dentro da área segura (abaixo dos 200 px de cima);
  - **Rótulo** curto (2–5 palavras) no centro do plano;
  - **Frase-manifesto** fixa no terço de cima.
- Texto editável (`.mogrt` ou texto do Premiere) sempre que o editor for mexer depois. PNG só para arte fechada.
- **Nunca** escreva um texto que ninguém disse ou mandou. Nome de lugar sai da placa real.

## 3. Cartela final / CTA

- 3–4,5 s, fundo chapado com a cor da marca, uma frase de chamada e o @ ou link.
- **Tudo visível em até 1,2 s** (entrada curta). O resto do tempo é leitura.
- Só texto: sem ícone ou elemento que ninguém pediu.

## 4. Final

- **Recap:** último plano de 2–4 s + **fade pro preto** de ~1 s por keyframe de opacidade (100 → 0) no último clipe, ou cartela de agradecimento de ~2 s.
- **Música:** fade-out de 1–2 s junto com a imagem.
- **Institucional:** cartela CTA.

## 5. Transições

- **Corte seco** em quase tudo. A batida faz o trabalho.
- Dissolve só na abertura, no final ou entre blocos muito diferentes de um formato calmo (D).
- Transição com efeito (zoom, glitch, whip) só se o editor usar no padrão dele.

## 6. Entrega

- H.264, 1080×1920, 30 fps, ~16–20 Mbps, AAC 320 kbps.
- Nome do arquivo sem acento, no padrão do editor.
- Rode `medir_ritmo.py` no render e confira: duração, número de planos, mediana, loudness e true peak. Mande essa tabela junto.
