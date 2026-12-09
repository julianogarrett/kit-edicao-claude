# Linguagens que funcionam e menu de efeitos

Ponto de partida para cliente novo: escolha a mais próxima das referências dele e ajuste. A marca do cliente (logo, fonte, cores) vence qualquer padrão daqui. Para quem já tem skill, a linguagem é a da skill.

## 1. Talking head em tela cheia (simples e rápido)

- Pessoa ocupando a tela, recortada para o rosto ficar na metade de cima. Push lento (3–6% no plano) para não ficar parado.
- Legenda de 1–2 palavras no meio, logo abaixo da boca: olhos e palavras perto.
- Grafismo simples no terço de baixo (checklist que marca conforme é dito, par de ícones "app A → app B") num painel escuro arredondado, que lê em qualquer fundo.
- Armadilha da v1: flash, zoom e troca de layout demais. Aqui, calmo e legível vence.

## 2. Tela dividida educacional

- Divisão 50/50: grafismo em cima (1080 × 960) mudando a cada ~1 s, preso à fala; pessoa embaixo.
- Legenda pequena numa caixa preta, na linha entre as metades.
- Nas palavras importantes, corte para tela cheia com tipo grande e pesado na altura do peito.
- Grafismo de cima: telas que parecem reais (janela de app, chat, linha do tempo), gráfico simples, palavra única grande, ícones.
- Câmera num movimento contínuo e lento, não em vários pulos (um scroll lento enquanto o cursor arrasta arquivos um a um).
- Grafismo feito fora do Premiere: renderize em quadro inteiro 1080 × 1920 transparente com a arte no lugar, para não precisar posicionar.

## 3. Cinematográfico (look de podcast em preto e branco)

- Preto e branco, um pouco escuro, vinheta e grão.
- Texto entra palavra por palavra: sans pequena e limpa na maioria, serifa itálica elegante nas palavras-chave, condensada pesada em caixa alta nas palavras grandes.
- Texto com blend de diferença: branco vira escuro em cima de área clara.
- **Palavras atrás da pessoa:** a palavra grande fica entre o fundo e a pessoa. Precisa recortar a pessoa em todo frame com um modelo de segmentação (`rembg`, grátis, local). **Exige instalar pacote Python: só com o ok do editor.** Sem ele, dá para fazer com máscara/rotoscopia no próprio Premiere.
- Cortes para preto nas palavras-chave, com grafismo num plano 3D inclinado (linha do tempo, forma de onda, filme) e profundidade de campo.
- Film burn quente nas entradas e saídas do preto, com velocidades diferentes.
- Flash invertido de 1 frame, só em transição.
- Música com o fim casado no fim do vídeo (back-timing).

## 4. Documental

- Imagem real (foto, arquivo, print) presa à palavra, em tela cheia, corte seco e zoom sutil.
- Cartelas curtíssimas em fonte pesada (ex.: Inter Black).
- Música carregando o primeiro terço; depois a voz manda.
- SFX com o pico no corte; preto 100% sem fade nas viradas.

## Menu de efeitos (use o que as referências usam, não tudo)

| Efeito | Regra |
|---|---|
| Punch-in em jump cut | +8–15% em cortes alternados do mesmo plano |
| Abertura | começa em ~120% sob flash branco, assenta em 100% em 1–1,5 s |
| Flash branco | só em troca de layout/tela; poucos |
| Flash invertido | 1 frame, só em transição |
| Push lento | 3–6% ao longo do plano, para nada ficar parado |
| Texto | fade + desfoque no lugar, rápido e assentando devagar; sem pop quicando |
| Texto atrás da pessoa | segmentação (rembg, com ok) ou máscara no Premiere |
| Blend de diferença | texto que inverte sobre áreas claras |
| Grão, vinheta, P&B | look cinematográfico |
| Film burn | entradas/saídas do preto, velocidade variando |
