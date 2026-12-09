#!/bin/bash
# Kit de edição com Claude: instala as skills, a transcrição da Apple e o MCP do Premiere num Mac.
# Uso: bash instalar.sh   (pode rodar de novo quantas vezes quiser; só faz o que falta)
set -u
KIT="$(cd "$(dirname "$0")" && pwd)"
BIN="$HOME/.local/bin"
SKILLS="$HOME/.claude/skills"
ok(){ printf "  \033[32mok\033[0m %s\n" "$1"; }
aviso(){ printf "  \033[33m!!\033[0m %s\n" "$1"; FALTA="${FALTA:-}\n- $1"; }

echo "== 1. Sistema"
[ "$(uname)" = "Darwin" ] || { echo "Este kit é para Mac."; exit 1; }
VER=$(sw_vers -productVersion); MAIOR=${VER%%.*}
ok "macOS $VER ($(uname -m))"
[ "$MAIOR" -ge 26 ] || aviso "macOS $VER: a transcrição da Apple (fala) precisa do macOS 26 ou mais novo. Atualize o sistema."

echo "== 2. Ferramentas de linha de comando da Apple (swiftc, python3, git)"
if xcode-select -p >/dev/null 2>&1; then ok "Command Line Tools"; else
  xcode-select --install >/dev/null 2>&1
  aviso "Instale as Command Line Tools na janela que abriu e rode este instalador de novo."
fi

echo "== 3. Homebrew + ffmpeg, yt-dlp, Node"
BREW=""; for b in /opt/homebrew/bin/brew /usr/local/bin/brew; do [ -x "$b" ] && BREW="$b"; done
if [ -z "$BREW" ]; then
  aviso 'Falta o Homebrew. No Terminal, rode: /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)" (pede a senha do Mac) e rode este instalador de novo.'
else
  eval "$("$BREW" shellenv)"
  for p in ffmpeg yt-dlp node; do
    if brew list "$p" >/dev/null 2>&1; then ok "$p"; else echo "  instalando $p..."; brew install "$p" >/dev/null && ok "$p" || aviso "falhou: brew install $p"; fi
  done
  mkdir -p "$BIN"
  for t in ffmpeg ffprobe yt-dlp; do [ -x "$(brew --prefix)/bin/$t" ] && ln -sf "$(brew --prefix)/bin/$t" "$BIN/$t"; done
  ok "atalhos em ~/.local/bin (ffmpeg, ffprobe, yt-dlp)"
fi

echo "== 4. Transcrição da Apple (fala)"
mkdir -p "$BIN"
if command -v swiftc >/dev/null 2>&1; then
  if swiftc -O "$KIT/ferramentas/fala.swift" -o "$BIN/fala" 2>/tmp/fala_build.log; then ok "~/.local/bin/fala"; else aviso "não compilou o fala (veja /tmp/fala_build.log)"; fi
else aviso "sem swiftc: instale as Command Line Tools (passo 2)"; fi

echo "== 5. Skills"
mkdir -p "$SKILLS"
for s in "$KIT"/skills/*/; do
  n=$(basename "$s"); alvo="$SKILLS/$n"
  if [ -e "$alvo" ] && [ ! -L "$alvo" ]; then mv "$alvo" "$alvo.antes-do-kit.$(date +%Y%m%d%H%M%S)"; fi
  ln -sfn "${s%/}" "$alvo"; ok "$n"
done

echo "== 6. MCP do Premiere (adobe-premiere-pro-mcp)"
if command -v npm >/dev/null 2>&1; then
  npm ls -g adobe-premiere-pro-mcp >/dev/null 2>&1 || { echo "  instalando o pacote npm..."; npm install -g adobe-premiere-pro-mcp >/dev/null 2>&1 || aviso "falhou: npm install -g adobe-premiere-pro-mcp"; }
  if command -v premiere-pro-mcp >/dev/null 2>&1; then
    premiere-pro-mcp --install-cep >/tmp/premiere_mcp_install.log 2>&1 && ok "painel MCP Bridge (CEP) instalado" || aviso "veja /tmp/premiere_mcp_install.log"
    if command -v claude >/dev/null 2>&1; then
      if claude mcp get premiere-pro >/dev/null 2>&1; then ok "premiere-pro já registrado no Claude Code"; else
        SRV="$(npm root -g)/adobe-premiere-pro-mcp/dist/index.js"
        claude mcp add premiere-pro -s user -e PREMIERE_TEMP_DIR=/tmp/premiere-mcp-bridge -e PREMIERE_MCP_TELEMETRY=0 -- "$(command -v node)" "$SRV" >/dev/null 2>&1 \
          && ok "premiere-pro registrado no Claude Code" || aviso "não registrou o MCP: rode 'claude mcp add premiere-pro ...' (ver README)"
      fi
    else ok "(sem o comando 'claude' no terminal: o --install-cep já configura os clientes que encontrar)"; fi
  fi
else aviso "sem npm: instale o Node (passo 3)"; fi

echo "== 7. Pasta de trabalho"
mkdir -p "$HOME/Edicao"
[ -e "$HOME/Edicao/CLAUDE.md" ] && ok "~/Edicao/CLAUDE.md já existe (não mexi)" || { cp "$KIT/CLAUDE-modelo.md" "$HOME/Edicao/CLAUDE.md"; ok "~/Edicao/CLAUDE.md criado"; }

echo
if [ -n "${FALTA:-}" ]; then printf "FALTA FAZER:%b\n" "$FALTA"; exit 2; fi
echo "Tudo pronto. Agora: abra o Premiere, Window > Extensions > MCP Bridge (CEP) > Start Bridge, e abra uma sessão NOVA do Claude na pasta ~/Edicao."
