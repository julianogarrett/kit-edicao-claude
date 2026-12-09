# Sound design: camadas, regras e níveis

Som bom deixa o vídeo com cara de caro, mas fica **embaixo da voz**. Mantenha uma biblioteca própria de SFX organizada por tipo. Só som com direito de uso. Onde a skill do cliente já define som, ela manda.

## Camadas

1. **Transições:** riser com o pico exatamente no corte para uma tela nova, um impacto no corte, obturador ou pop suave na volta.
2. **Cliques:** clique baixo quando cada palavra/legenda pousa; clique de mouse de verdade onde um cursor clica.
3. **Digitação:** som curto de teclado embaixo de texto que digita letra a letra.
4. **Pops e tiques:** pop de UI quando entra um bloco de legenda ou card; tiquezinho quando itens passam num scroll.
5. **Movimento:** whoosh arejado ou granular para o que se mexe dentro do plano (zoom out, scroll, plano 3D girando).
6. **Textura:** estalo de film burn, impacto grave quando uma palavra grande pousa, swell curto no maior momento.
7. **Música:** cama a ~−20 a −25 dB embaixo da voz, com o fim casado no fim do vídeo.

## Regras

- **Whoosh nunca em corte seco** entre dois planos: nada se mexe num corte. Whoosh é só para movimento de verdade.
- **O mesmo arquivo não toca duas vezes em 2 s.** Alterne variações.
- **Cada corte ganha um riser diferente.** Riser repetido é a primeira coisa que se nota.
- **Alinhe pelo pico:** o ponto mais alto do som cai no evento (pico do riser no corte, clique no primeiro frame da palavra). Na premiere-base: início = corte − pico.
- **Não empilhe vários sons no mesmo frame.** Se o corte já tem impacto, tira o clique.
- **Lista de SFX:** cada som colocado com arquivo, tempo, nível e porquê (em `99. Temp` do projeto). Serve para responder "que som é esse em 0:07?" e para refazer quando a edição muda.

## Níveis de referência (pico)

| Camada | Nível |
|---|---|
| Voz | −6 a −3 dBFS |
| Impacto e riser | −18 a −24 dBFS |
| Clique | ~−25 dBFS |
| Pop e tique | ~−30 dBFS |
| Textura | −30 a −36 dBFS |
| Música | −20 a −25 dB embaixo da voz |
| Mix final para redes | ~−14 LUFS integrado, true peak −1 dB |

Volume que o editor já pediu num cliente vale mais que esta tabela.

## Fora do Premiere

**Emenda de áudio feita por código (ffmpeg, Node, Python) nunca é seca**: cada trecho cortado leva fade de 8 ms na entrada e na saída (`afade=t=in:st=0:d=0.008,afade=t=out:st=<dur-0.008>:d=0.008`), ou `acrossfade` curto quando dois trechos de música se encontram. Corte seco no meio da onda dá estalo. Vale para trilha remontada, áudio montado a partir de cortes e qualquer arquivo de som que sai daqui. No Premiere não se aplica: lá o crossfade é do editor.

Você não ouve. Diga que os níveis foram medidos e a posição conferida pela forma de onda, e que o clima e o equilíbrio precisam do ouvido do editor.
