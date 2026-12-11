# Prompt de instalação

Abra o app do Claude, aba **Code**, numa pasta qualquer, e cole o texto abaixo:

---

```
Quero montar meu setup de edição de vídeo com IA no Premiere. Instala pra mim o kit de https://github.com/julianogarrett/kit-edicao-claude seguindo estes passos, me explicando em português, de forma curta, o que está fazendo:

1. Clona o repositório em ~/kit-edicao-claude (se já existir, faz git pull).
2. Lê o README.md e o instalar.sh antes de rodar, pra saber o que vai acontecer.
3. Roda: bash ~/kit-edicao-claude/instalar.sh
4. Se o instalador disser "FALTA FAZER", me diz exatamente o que eu preciso fazer (por exemplo instalar o Homebrew no Terminal, que pede a minha senha do Mac, ou instalar as Command Line Tools na janela que abriu). Espera eu avisar que fiz e roda o instalador de novo, até sair "Tudo pronto".
5. No fim, me mostra uma tabela com o que ficou instalado (skills, ffmpeg, yt-dlp, fala, MCP do Premiere) e me ensina os 3 passos finais: abrir o Premiere, Window > Extensions > MCP Bridge (CEP) > Start Bridge, e abrir uma sessão NOVA do Claude na pasta ~/Edicao.
6. Me dá 4 exemplos de pedidos pra testar: um de decupagem, um de cliente novo com referências, um de conferir cortes e um de montagem de cobertura (recap na batida com takes soltos).

Não instala nada além do que o instalador pede sem me perguntar antes.
```
