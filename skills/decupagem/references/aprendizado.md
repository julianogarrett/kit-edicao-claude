# Aprendizado da decupagem

O que você (editor) decidiu e corrigiu. **Vale mais que o resto da skill.** Regra nova de conteúdo vai também no perfil do cliente; regra técnica, em `tecnica.md`.

Formato de cada entrada:

```
## AAAA-MM-DD: <vídeo / cliente>
- O que o Claude fez × o que você mudou (com números: quanto tirou, quanto devolveu, onde).
- Regra que fica (se você aprovou).
```

## Regras de partida (já testadas)
- **Respiro não entra, o corte é em cima da palavra.** O detector de silêncio conta respiração como som; o início do clipe fica a ~10 ms da palavra.
- **O fim do clipe mantém a cauda da palavra.** Não apare o fim.
- **Não confie em palavra estranha da transcrição:** pode ser uma palavra curta esticada ("com" virou "câncer"). Não tire por isso.
- **Correções típicas de um editor na primeira versão:** respiro forte no começo do clipe (até ~0,5 s, sem tom), respiro no meio da frase, final que devia terminar no punchline, item de lista repetido, take trocado por um melhor.

## Pares para treinar
Quando a decupagem do Claude estiver pronta e você ajustar, anote aqui a pasta e a sequência final para rodar `decupagem.py comparar`.

| Data | Vídeo | Pasta de decupagem | Sequência final | Comparado? |
|---|---|---|---|---|
