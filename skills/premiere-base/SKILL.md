---
name: premiere-base
description: Base comum para qualquer trabalho no Adobe Premiere Pro pelo MCP Bridge (adobe-premiere-pro-mcp). Cobre conectar e diagnosticar o Bridge (readOnly, ponte caída, sessão nova para carregar o MCP), pedir a autorização de ExtendScript, ler a sequência (dump e transcrição do .prproj), colocar clipes sem apagar vizinhos, efeitos via QE, keyframes com ease, limites do Bridge e as ferramentas locais (yt-dlp, ffmpeg, Swift). Use sempre que o pedido envolver Premiere, MCP Bridge, timeline, sequência, .prproj, "conecta no Premiere", ExtendScript ou B-roll na timeline, mesmo quando outra skill (edicao-base, decupagem ou uma skill de cliente) também se aplicar. Nesse caso, carregue as duas.
---

# Premiere base: Bridge, leitura e escrita seguras

Esta skill é a fundação técnica. As outras skills dizem **o que** editar; esta diz **como** mexer no Premiere sem quebrar nada. Fale em português, de forma informal. O editor costuma mandar áudio em mensagens longas: separe o que é **regra geral** do que é **pontual**.

| Arquivo | Conteúdo |
|---|---|
| `references/tecnico.md` | Como o Bridge e o ExtendScript se comportam: unidades, armadilhas e o que não dá pra fazer. **Leia antes de escrever script** |
| `scripts/lib.jsx` | Funções ExtendScript: `T`, `getSeq`, `findItem`, `ensureBin`, `place`, `comp`, `prop`, `kf`/`setKeys`, `db`/`lvl`, `applySmoothUp`, `LABEL` |
| `scripts/dump_sequencia.jsx` | `dumpSeq(id, arquivo.tsv)`: todos os clipes, tempos, efeitos, escala/posição, volume e marcadores |
| `scripts/dump_prproj.py` | Dump **offline**, direto do `.prproj` (sem Premiere): faixa, tempos, in, mídia, efeitos. Serve para autosaves e para comparar versões sem abrir o projeto |
| `scripts/comparar_prproj.py` | `claude.tsv final.tsv [--desloca N]`: o que o editor tirou, pôs e mudou, alinhado pela V1 |
| `scripts/transcricao.py` | Lê a transcrição guardada no .prproj e devolve `words.json` (palavra → minutagem na timeline) + `texto.txt` |
| `scripts/sem_apoio.py` | Trechos longos só com o apresentador (pra cobrir com imagem) |
| `scripts/ease.py` | Curva de ease frame a frame (`ease.json`) para keyframes |
| `scripts/analisar_audio.py` | Tom, duração e subidas de música; pico de SFX; perfil de volume |
| `scripts/busca_imagens.py` | Busca de imagens grandes no Bing (URL + título) |
| `scripts/folha_contato.swift` | Folhas de contato de uma pasta de JPG + rostos (`faces.json`) |
| `scripts/rostos.swift` | Posição dos rostos em cada JPG (para anchor/crop) |
| `scripts/print_youtube.swift` | "Print" de vídeo do YouTube (capa, duração, avatar, título, canal, views) com dados reais |
| `scripts/preview_png.swift` | Prévia 960×540 de um PNG/JPG para conferir |

Chame os scripts pelo caminho completo: `~/.claude/skills/premiere-base/scripts/...`.

## 1. Conectar (sempre o primeiro passo)

1. `verify_premiere_connection`. Ele diz a versão, o projeto, a sequência ativa e se está em **`readOnly`**.
2. **`readOnly: true` é fixo no código do Bridge** e não quer dizer que o projeto está travado: a escrita funciona mesmo assim. Tente a edição; só se ela falhar peça pra conferir o painel Window › Extensions › MCP Bridge em "Connected".
3. **Ponte fora do ar**: verifique **uma vez**. Se continuar fora, peça pra abrir o painel MCP Bridge e clicar em **Start Bridge**. Não fique tentando em loop.
4. **As ferramentas `premiere-pro` não aparecem na sessão**: o Claude Code só carrega servidor MCP novo ao **abrir uma sessão nova**. Diga isso; não reinstale nada.
5. **Reinstalar/atualizar** só se o editor pedir: `npm install -g adobe-premiere-pro-mcp@latest && premiere-pro-mcp --install-cep`, depois `premiere-pro-mcp --doctor`.
6. **ExtendScript precisa de autorização explícita em cada sessão.** Peça na primeira mensagem, junto com as outras confirmações. Sem isso o trabalho vira milhares de chamadas.

Muitas ferramentas do Bridge ficam escondidas: use `search_tools` (consulta em linguagem natural ou regex) → `get_tool_schema` → `invoke_tool`. Não invente nomes de ferramenta.

## 2. Regras de segurança (valem para todo projeto)

- **V1/A1 são do editor.** Os cortes de fala e os crossfades (Cmd+Shift+D) são dele. Não remova, não apare e não mova nada nelas, a não ser que ele peça com essas palavras. Exceção: vídeo que chega só com bruto é decupado pela skill `decupagem`, numa sequência nova; depois que ele mexe, vale a regra.
- **Trabalhe numa cópia.** Antes de uma etapa grande, duplique a sequência (`Nome_v01`, `Nome_BACKUP_antes_<etapa>`). Nome de sequência com underline separando os campos. Nunca edite a original sem ele pedir.
- **Ele mexe ao mesmo tempo que você.** Antes de cada lote, confira `app.project.activeSequence` e use o ID da sequência. Se a contagem de clipes mudar sozinha, **pare e pergunte** antes de remover qualquer coisa. Não reverta mudanças dele.
- **Lotes de ~20 operações, um por vez**, conferindo a contagem entre eles. Lotes em paralelo derrubam o Bridge. **Nunca mande duas chamadas `execute_extendscript` na mesma mensagem.** Comandos que passam de 45 s continuam rodando: espere e confira.
- **Não salve o projeto** sem ele pedir. Diga no fim se está salvo ou não.
- **Nunca apague arquivo.** O que sobrar vai para uma pasta `99. Temp` do projeto.
- **Para trocar mídia já colocada**: regere o arquivo com o **mesmo nome, na mesma pasta**, e ele relinka (vale para PNG; para vídeo, veja `tecnico.md`).
- **Defina a label do item no projeto antes de colocar** (a cor do clipe já na timeline só muda pela UI).
- **Você não ouve o áudio.** Diga sempre o que conferiu (frames exportados, contagens) e o que ele precisa escutar.

## 3. Ler o projeto

1. `dumpSeq(id, '<scratchpad>/dump.tsv')` com a `lib.jsx` carregada (padrão `$.evalFile(lib); $.evalFile(script); return main();`). O arquivo sai com `\r`: `tr '\r' '\n'`.
2. `python3 transcricao.py PROJETO.prproj dump.tsv PASTA` → `words.json` e `texto.txt`. Leia o texto inteiro antes de planejar.
3. Texto de Graphics não aparece no dump: exporte frames (`export_frame` do Bridge ou `exportFramePNG` do QE, que só funciona na sequência **ativa**) e olhe.

## 4. Escrever na timeline (resumo; detalhes em `references/tecnico.md`)

- **Grade de frames.** Todo início/fim de clipe em frame inteiro da sequência (`seq.timebase` = ticks por frame; 254016000000 ticks/s). Tempo em segundos solto (ex.: 168,001 s) deixa vão de fração de frame = "frame fantasma". O `place()` da `lib.jsx` já encaixa. Depois de cada lote, confira: nenhum clipe fora da grade e nenhum vão < 3 frames.
- **Sempre** defina in/out do item antes do `overwriteClip`, inclusive em stills. Sem isso o clipe entra com a duração inteira e **apaga tudo que vem depois na faixa**. Use `place()` da `lib.jsx`.
- Vídeo por cima de imagens já colocadas pode **comer frames ou apagar vizinhos**: depois de cada lote, confira clipe por clipe contra o plano.
- **Nunca use subclipe na timeline.** Sempre o arquivo inteiro com in/out, para o editor poder esticar o clipe.
- B-roll baixado entra **só com imagem**: baixe sem áudio; se o arquivo tiver áudio, remova o áudio do clipe na timeline (só na janela que você colocou).
- `remove_from_timeline` do Bridge é ripple por padrão: sempre passe `deleteMode: "lift"`.
- Efeitos só via QE. Keyframes **nunca lineares**: use `ease.json` + `setKeys`.
- SFX: início = corte − pico do som.

## 5. Material da internet

- **Vídeo do YouTube**: `~/.local/bin/yt-dlp`. Para B-roll: `-f "bv*[vcodec^=avc1][height<=1080]"` (só imagem) e confira a resolução depois. ffmpeg/ffprobe em `~/.local/bin`.
- **Imagens**: `busca_imagens.py` + `curl` para a pasta do projeto. Nunca execute nada baixado. Antes de importar, rode `file -b` em toda imagem: WebP com nome `.jpg` trava o import (converta com `sips -s format jpeg`).
- **Sem banco de imagem com marca d'água.** Se não existir imagem real do assunto, deixe o trecho sem imagem e avise.
- **Navegador**: use a extensão Claude in Chrome ou o navegador embutido do app. Não rode o binário do Chrome pelo terminal. Baixe arquivos com `curl`.
- **Google Drive sincronizado**: importar direto da pasta do Drive pode travar o Premiere. Copie para uma pasta local antes.

## 6. Organização sugerida de pastas

Um projeto por pasta: `<Cliente>/<Mês>/<Vídeo>/{00. Projeto, 01. Brutos, 02. Brolls, 03. Renders, 04. Capas, 99. Temp}`. Gravação do cliente em `01. Brutos`; tudo que for baixado da internet é B-roll (`02. Brolls`). Mova antes de importar no Premiere.

## 7. Fechar a etapa

Mostre o que mudou com números (clipes por faixa, cobertura, minutagens), frames exportados dos pontos-chave, o que **não** conseguiu verificar, se o projeto foi salvo e onde ficaram os arquivos novos. Se aprender algo técnico novo do Bridge, acrescente em `references/tecnico.md` com a data.
