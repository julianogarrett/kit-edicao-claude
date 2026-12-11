# Escolher takes

Cobertura chega com muito material parecido e pouco material bom. O trabalho é **descartar**. A reclamação que mais se repete nas correções é sempre a mesma: "tem muitos takes parecidos".

## 1. Antes de escolher: o inventário

Rode `inventario.py varrer` e leia a folha de contato **inteira** antes de escolher qualquer coisa. Num `notas.csv` (ou direto no `takes.csv`), anote para cada take:
- o que mostra (quem, onde, que ação);
- o melhor trecho (in e out em segundos);
- os problemas (tremido, fora de foco, alguém passando na frente, marca d'água).

Os avisos do inventário dizem o que tratar antes de usar:

| Aviso | O que fazer |
|---|---|
| VP9/AV1 | Converter para H.264 (`ffmpeg -c:v libx264 -crf 16 -c:a aac`), salvar como `<nome>_h264.mp4` ao lado do original. O Premiere importa VP9 mal ou nem importa |
| HLG/PQ | É HDR do iPhone. Funciona numa sequência SDR, mas **nunca** crie a sequência a partir dele. Ver `cor-e-acabamento.md` |
| ROT90 | Vertical gravado com rotação. A escala certa costuma ser 50 (4K) numa sequência 1080×1920 |
| 720p/baixa | Só use em plano curto. Não amplie acima de 100% |
| ESTOURADO / ESCURO | Correção na `cor-e-acabamento.md`. Se nem a correção salva, descarte |
| DESFOCADO | Confira na folha. Movimento de câmera rápido também marca; só descarte se o assunto estiver mole |
| MUDO / SEM_AUDIO | Normal em cobertura musical. Só importa se o formato usa som original (D) |
| WEBP_COMO_JPG | Converter de verdade para JPG antes de importar: com a extensão errada, a importação trava |

## 2. Critérios, na ordem

1. **Conta algo:** tem gente fazendo alguma coisa, um rosto reagindo, um objeto que identifica o lugar. Parede vazia, chão ou corredor sem ninguém só entram como respiro.
2. **Tem um momento:** dentro do take, escolha o trecho onde acontece algo (o grito, o gesto, a peça girando), não o começo do arquivo. O in-point é o momento menos 0,2–0,4 s.
3. **Não se repete:** compare com os já escolhidos. Mesmo lugar, mesmo enquadramento e mesma luz contam como **um** take só. Fique com o melhor.
4. **Tecnicamente aceitável:** foco no assunto, sem tremido forte, exposição recuperável.
5. **É material bruto:** não use reel de terceiros já editado (com SFX, efeito, texto, legenda ou marca d'água de outro perfil), nem cortando a marca. A fonte é a gravação do cliente, o Drive dele ou a conta oficial do evento ou marca.

## 3. Variedade no corte

Dois planos seguidos têm de mudar pelo menos **uma** destas coisas:
- tamanho do plano (aberto → médio → close);
- assunto (palco → plateia → objeto);
- direção do movimento;
- luz ou cor dominante.

Padrões que funcionam em recap:
- aberto (onde estamos) → close (quem) → reação (plateia) → detalhe;
- dois closes de rostos diferentes em seguida, só se a luz ou a cor mudar.

Depois de montar o plano, rode `similares.py`. Ele aponta:
- **PARECIDO** (cor e desenho quase iguais a um dos 4 planos anteriores): troque um dos dois, ou afaste-os;
- **MESMO_TAKE** (o mesmo arquivo em trechos a menos de 3 s um do outro): é o mesmo plano duas vezes, então fique com um;
- **REPETIDO** (o mesmo arquivo usado 3 vezes ou mais): reveja, a menos que seja de propósito.

O script não substitui o olho: confira os pares na folha (`--folha`) antes de trocar.

## 4. Quanto usar de cada coisa

- **Assunto principal** (a estrela, o produto, a atividade central): o maior bloco, ~25–30% do vídeo.
- **Gente reagindo:** pelo menos 1 a cada 5–6 planos em recap. É o que dá clima.
- **Fachada, placa ou logo:** 1 por bloco, no começo.
- **Rosto de apresentador ou repórter** (quem estava cobrindo): fora do recap, a menos que o pedido diga o contrário.

## 5. Fotos

- Só se o pedido aceitar ("só takes" = nenhuma foto).
- Em recap, as fotos entram **em rajada** (5 quadros cada, num compasso cheio), nunca soltas no meio dos takes.
- Fotos da rajada: todas diferentes entre si, sem duas do mesmo instante. Ordene por cor ou por assunto para a rajada "piscar" bem.
- Foto grande (5000 px ou mais): escala ~32% numa sequência 1080×1920. Num formato calmo, um Ken Burns lento (32 → 34,5).

## 6. Quando falta material

Não invente. O bloco sem material vira um **marcador laranja com a duração reservada**. Não use banco de imagem nem imagem gerada por IA. No fim, diga o que faltou e de onde poderia vir (quem filmou, que pasta do Drive, a conta oficial).
