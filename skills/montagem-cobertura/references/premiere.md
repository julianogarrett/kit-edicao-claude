# Premiere: montar a cobertura sem quebrar nada

Base técnica: a skill `premiere-base` (conexão do Bridge, `lib.jsx`, `place`, keyframes). Aqui fica só o que é próprio de montar cobertura.

## 1. Sequência

- **Copie uma sequência existente do mesmo formato** do projeto, ou crie pelo preset vertical **"Social Media Portrait 9x16 30 fps"** (1080×1920, Rec.709).
- **Nunca** crie a sequência arrastando um clipe de iPhone (HLG): ela nasce HDR e o render sai lavado. Confira `workingColorSpace` / o espaço de cor da sequência antes de começar.
- Nome com underline: `<Titulo>_v01`, `<Titulo>_v02_vo`, `<Titulo>_BACKUP_antes_<etapa>`. Nunca middot (·).
- Ao clonar uma sequência, a cópia é a de **sequenceID novo**. Não confie em "a última da lista": já pegou a errada.
- **Vários vídeos do mesmo pedido** ficam numa sequência só, um depois do outro, com 2–5 s de preto entre eles e um marcador com o nome. Nunca aninhado.
- Edite a sequência que o editor indicou. Não crie outra se ele disse "nessa timeline".

## 2. Faixas

| Faixa | Uso |
|---|---|
| V1 | montagem principal (ou fala, se houver; nesse caso V1/A1 são do editor) |
| V2 | cobertura sobre fala / B-roll |
| V3 | headline, placa, nome |
| V4 | cartelas, título, CTA |
| A1 | som original (VO ou fala) |
| A2–A3 | música (trancada) |

Num recap só com música, a montagem vai na V1 (ou na V2, se o editor deixou algo na V1). O áudio dos takes sai.

## 3. Bins

Um bin por origem: `Takes Dia 1`, `Fotos`, `Musica`, `VO`. Importe **antes** de montar e mova a mídia para a pasta do projeto **antes** de importar (nunca deixe nada importado do Downloads).

## 4. Rodar o plano

```js
// 1ª chamada
$.evalFile('~/.claude/skills/premiere-base/scripts/lib.jsx');
$.evalFile('<pasta>/plano_config.jsx');
$.evalFile('~/.claude/skills/montagem-cobertura/scripts/colocar_plano.jsx');
return importar();
```

A importação é **assíncrona**. Espere alguns segundos e só depois faça a 2ª chamada, com `return colocar();` no lugar de `importar()`. Depois, a 3ª chamada com `return conferir();`.

**Um `execute_extendscript` por vez.** O Bridge não aguenta chamadas em paralelo, nem duas sessões do Claude no mesmo Premiere.

## 5. Armadilhas conhecidas

- **Arquivos com o mesmo nome em pastas diferentes** (câmera reinicia a numeração a cada dia): ache o item pelo **caminho** (`getMediaPath`), nunca pelo nome. O `colocar_plano.jsx` já faz isso.
- **`overwriteClip` come quadro do vizinho** quando o in/out não está exato. Use o `place()` da lib, que fixa in/out e confere a duração. Depois, `conferir()` aponta LASCA (pedaço de menos de 2 quadros) e VAO.
- **O áudio vai para a faixa de áudio de mesmo índice** da faixa de vídeo. Colocar na V2 escreve na A2, e se a A2 é a música, ela é apagada. Por isso: trave a música (`CFG.travar`) e remova o áudio dos takes só **dentro da janela de tempo** do plano e **só dos arquivos do plano**.
- **Nunca monte no fim da timeline para mover depois.** Mover em lote pelo script desalinha tudo. Coloque direto na posição final, em ordem.
- **Foto sem in/out** entra com a duração padrão de imagem (5 s) e passa por cima do resto. Sempre com in/out.
- **Nunca subclipe.** Clipe inteiro com in/out, para o editor poder esticar.
- `exportFramePNG` só funciona na **sequência ativa** e ignora opacidade. Para a folha final, ative a sequência antes, ou renderize com o Media Encoder e faça a folha com `medir_ritmo.py --folha`.

## 6. Escalas (sequência 1080×1920)

| Fonte | Escala |
|---|---|
| Vertical 4K (2160×3840), ou iPhone com rotação 90 | 50 |
| Vertical 1080×1920 (reel, celular) | 100 |
| Horizontal 1920×1080 preenchendo o vertical | 178 |
| Horizontal 4K preenchendo o vertical | 89 |
| Reel com tarja/legenda queimada (cortar a tarja) | 160–204, reposicionando |
| Foto de ~6000 px | ~32 (Ken Burns lento até 34,5, se o formato for calmo) |

Calcule: `escala = 1920 / altura_da_fonte × 100` (vale para vertical e para horizontal preenchendo a altura). Se o inventário marca ROT90, a altura é a maior dimensão.

## 7. Marcadores

- Um por bloco (nome do bloco, cor fixa por bloco). `plano.py` já gera.
- Laranja = falta material (com a duração reservada).
- Vermelho = algo que o editor precisa decidir.

## 8. Antes de entregar

- `conferir()` sem LASCA nem VAO dentro do vídeo.
- Faixas de música: "Faixas travadas intactas: SIM".
- Exporte um quadro do meio de cada plano (ou o render) e monte a folha final.
- **Não salve o projeto** sem ele pedir. Diga no fim se está salvo.
