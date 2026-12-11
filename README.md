# Kit de edição de vídeo com Claude

Skills para editar no **Adobe Premiere Pro** com o **Claude Code** (app do Claude, aba Code), testadas em produção real de vídeos para YouTube, Reels, TikTok e Shorts.

| Skill | O que faz |
|---|---|
| `premiere-base` | Fundação técnica: conectar no Premiere pelo MCP Bridge, ler a timeline, colocar clipes sem apagar vizinhos, efeitos, keyframes com ease, e um caderno com dezenas de armadilhas já resolvidas (`references/tecnico.md`) |
| `decupagem` | Tira retakes, falsos começos e bastidor do bruto, corta em cima da palavra sem respiro e monta numa sequência nova. Aprende com o seu ajuste (`comparar`) |
| `edicao-base` | Método: cliente novo (bruto + referências → brief com números → v1 → revisões → skill do cliente), área segura do vertical, checagem de corte (`checar_cortes.py`), sound design e níveis, entrega para redes |
| `montagem-cobertura` | Vídeo feito de takes soltos, sem talking head nem roteiro: recap de evento na batida, "só imagens" que recebe voice over depois, VO sobre cobertura, institucional observacional, lista com rótulos. Inventário com folha de contato e avisos, detecção de BPM/compasso/drop, plano conferido (takes parecidos, vão, lasca) e colocação no Premiere |

Cada skill tem um `SKILL.md` (o que o Claude lê primeiro) e sub-skills em `references/` (lidas quando precisa) e `scripts/` (ferramentas prontas).

## Requisitos

- Mac com **macOS 26** ou mais novo (a transcrição usa o motor da Apple, local e grátis)
- **Adobe Premiere Pro** 2025 ou mais novo
- **App do Claude** com a aba Code (plano Pro ou Max)

## Instalar

O jeito fácil: abra o Claude Code e cole o prompt de [`PROMPT.md`](PROMPT.md). Ele baixa este repositório e roda o instalador.

Na mão:

```bash
git clone https://github.com/julianogarrett/kit-edicao-claude.git ~/kit-edicao-claude
bash ~/kit-edicao-claude/instalar.sh
```

O instalador:
1. confere o macOS e as Command Line Tools da Apple;
2. instala `ffmpeg`, `yt-dlp` e `node` pelo Homebrew e cria atalhos em `~/.local/bin`;
3. compila a transcrição da Apple (`ferramentas/fala.swift` → `~/.local/bin/fala`);
4. liga as skills em `~/.claude/skills` (links: um `git pull` já atualiza);
5. instala o MCP do Premiere (`adobe-premiere-pro-mcp` + painel CEP) e registra no Claude Code;
6. cria a pasta `~/Edicao` com um `CLAUDE.md` de regras da casa (edite à vontade).

Depois: abra o Premiere → **Window › Extensions › MCP Bridge (CEP)** → **Start Bridge**, e abra uma **sessão nova** do Claude na pasta `~/Edicao`. Peça: "conecta no Premiere".

## Atualizar

```bash
git -C ~/kit-edicao-claude pull
```

## Como usar no dia a dia

- "Decupa os brutos dessa pasta" → `decupagem` monta `Nome_decupagem_Claude` na timeline.
- "Esse cliente é novo, aqui estão 3 referências" → `edicao-base` estuda, escreve o brief e espera seu ok.
- "Monta um recap de 40 s na batida com os takes dessa pasta" → `montagem-cobertura` faz inventário, acha a batida, mostra o plano com folha de contato e só depois coloca na timeline.
- "Confere os cortes da sequência" → `checar_cortes.py` aponta palavra comida, pausa morta e retake que escapou.
- Quando você corrigir algo e disser "isso é regra", o Claude grava na skill. É assim que o kit vira o seu jeito de editar.
