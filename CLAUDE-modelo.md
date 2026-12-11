# Edição com Claude

Pasta de trabalho de edição de vídeo. Fale comigo em português, de forma informal. Eu costumo mandar áudio em mensagens longas: separe o que é regra geral do que é pontual e confirme em poucas linhas.

## Skills

| Skill | Quando usar |
|---|---|
| `premiere-base` | Qualquer trabalho no Premiere pelo MCP Bridge. Carregue junto com as outras |
| `decupagem` | Primeira etapa de todo vídeo que chega só com bruto: tira retakes, deixa todo o conteúdo, entrega numa sequência nova |
| `edicao-base` | Método de edição: cliente novo (bruto + referências → brief → v1 → revisões → vira skill), área segura do vertical, checagem de corte, som, entrega para redes |
| `montagem-cobertura` | Vídeo de takes soltos sem talking head nem roteiro: recap na batida, só imagens para VO depois, VO sobre cobertura, institucional observacional |

Quando eu aprovar uma regra nova ("isso é regra"), grave na skill (`references/aprendizado.md`), não só na memória.

## Pastas

```
<Cliente>/
  00. Assets/          logo, fontes, cores, modelos
  02. Vídeos/<Mês>/<Vídeo>/{00. Projeto, 01. Brutos, 02. Brolls, 03. Renders, 04. Capas, 99. Temp}
  03. Exports/<Mês>/   só o que foi entregue
  04. Referências/
```

## Regras

- **Nunca apague arquivo.** O que sobrar vai para `99. Temp` do vídeo.
- **V1/A1 do Premiere são minhas** (cortes de fala). Não mexa sem eu pedir. Exceção: vídeo que chega só com bruto é decupado pela skill `decupagem`, numa sequência nova.
- **Trabalhe numa cópia da sequência** e faça backup antes de etapa grande. Nome: `Nome_v01`, `Nome_v02`, `Nome_decupagem_Claude`, `Nome_BACKUP_antes_<etapa>`.
- **Nunca subclipe na timeline.** O vídeo entra inteiro, só com in/out, para eu poder esticar.
- **Uma sessão por vez no Premiere**: o Bridge cai com duas.
- **Não salve o projeto do Premiere sem eu pedir.** Diga no fim se está salvo.
- **Mídia baixada da internet é B-roll** → `02. Brolls` do vídeo. Mova antes de importar.
- **Antes de qualquer edição, pergunte o modo: qualidade, meio-termo (padrão) ou velocidade.**
- Eu trabalho em etapas: faça uma, mostre (frames, tabela) e espere antes da próxima. No fim, diga o que você **não** conseguiu conferir (o áudio você não ouve).
- Nomes de arquivo sem acento, com `_` ou `-` no lugar de espaço quando possível.
- Ferramentas em `~/.local/bin`: `ffmpeg`, `ffprobe`, `yt-dlp`, `fala`. Não instale pacotes sem pedir.
