# Estudo de redes sociais (resumo do que serve para nós)

(v2, 01/12: incluídos também `reports/Crescimento de conta no TikTok.md` — pesquisa com fontes oficiais/estudos/relatos —,
`estudos/ep4/agente_retencao.md`, `agente_emocao.md`, `agente_som_imagem.md` e `CONHECIMENTO_EXTRA.md`; parte desses estudos
foi produzida com o modelo Fable 5.2, segundo o Guilherme.)

Fonte: pasta do Guilherme no PC, `Desktop\Videos para TikTok e Instagram` (projeto de vídeos animados de ciência/humor,
outro tema), lida em 01/12/2026: `estudos/MANUAL_VIRAL.md` (o que manda lá), `GUIA_DO_GANCHO.md`,
`DIRETRIZES_PRODUCAO.md`, `PLANO_QUALIDADE_VISUAL.md`, `ep4/CHECKLIST_GANCHO.md`, `ep8/PRE_PRODUCAO_v2.md` e o código
do Ep. 8 (`Episodio8v3.tsx`). Aqui só o que se aplica a vídeo de igreja/evento.

## 1. O número que decide: os 3 primeiros segundos
Meta deles: **≥ 65% ainda assistindo aos 3 s** (Ep. 3 com 71% → 27 mil views; 48–50% → 200–600 views).
Regras medidas nos vídeos que viralizaram:
- **Algo acontecendo no quadro 0** (nada de tela parada, logo entrando devagar ou pessoa só falando).
- **A melhor imagem é o quadro 0**, não guardada para depois dos 5 s.
- **Uma virada até ~2 s** (situação → consequência) e um evento com som até 3,5 s.
- **Texto na tela ≤ 6 palavras**, dizendo o conflito/a promessa, não título de tutorial.
- **Imagem clara e colorida** nos 3 s iniciais (eles medem: brilho 110–160, colorido ≥ 55). Vídeo escuro perde.
- **Som desde o início**; no máximo 3 efeitos em 5 s, **todos com fonte visível** (igual à nossa regra de luz com fonte).

## 2. Ritmo e retenção
- **Algo novo na tela a cada ~1 s**; troca de plano a cada 2–3 s; uma ideia por plano.
- **Nunca silêncio no meio** ("parou tudo = gancho pra sair").
- **Pergunta aberta** no começo, respondida só no fim; **pico "uau"** no meio; **fim = frase-pôster + a imagem mais forte**,
  emendando no começo se der (replay é o melhor sinal).
- **Música alta o bastante para ser sentida**; mudar a música/o clima a cada "época" ajuda a sentir a passagem.

## 3. Processo (o que evitou retrabalho lá)
1. Ideia + **3 opções de gancho** (só os 3 s) → prévia curta → aprovação.
2. **Storyboard** (tira de quadros) → **animatic** (vídeo em baixa com som e cortes) → só então o render final.
3. Quem produziu não aprova o próprio gancho: mostrar sem som para 2–3 pessoas e perguntar "o que vai acontecer?".
4. Toda ação grande com **sensação física**: antecipação + motion blur + som + reação.

## 4. O efeito "volta no tempo" (Ep. 8)
Cada REBOBINAR dura 16–34 quadros (0,5–1,1 s):
- clique do videocassete + **"◀◀ REBOBINAR"** no canto (e "▶▶ AVANÇAR" na volta);
- a cena atual **corre de trás para frente**, rápida; na metade troca pela época nova, que também chega de trás para frente;
- **fita rasgando**: tremor lateral com leve inclinação, faixas brancas horizontais aleatórias (modo "diferença"),
  pequeno desfoque e **flash branco** no meio da troca;
- **o ano rolando** grande no centro (1972 → 1970 → 1969…);
- cada época com filtro próprio (VHS/filme/P&B) e música própria entrando no tranco.
Funciona porque tem **motivo** (o personagem aperta rebobinar); sem motivo vira "glitch", que o Camp evita.

## 5. O que a pesquisa de crescimento diz (graus de confiança da própria pesquisa)
- **Oficial (TikTok):** seguidores e sucessos anteriores **não são fatores diretos**; terminar um vídeo longo é **sinal forte**.
  O TikTok não publica pesos; "compartilhar vale 5x curtir" é invenção.
- **Estudo:** **rever (replay) é o maior salto** de personalização medido; **compartilhamento** é o engajamento mais ligado a
  views (bem mais que comentário); engajamento normal ~4% das views.
- **Estudo (Buffer, 11,4 mi posts):** postar 2–5x/semana dá +17% por post, mas a **mediana não muda**; o que cresce é o topo.
- **Relato (não confiar):** horário mágico, "lote de teste de 300 pessoas", "postar pelo PC derruba", "shadowban".
  Views baixas quase sempre = gancho reprovado, não punição.

## 6. Retenção e emoção (estudos do Ep. 4)
- **Começar pelo pico (in medias res):** o quadro 0 é o meio da ação, não o começo; a imagem chega antes da palavra.
- **Uma pergunta longa aberta cedo e paga só no fim**; o pico "uau" antes de ~25 s; **escalada** (o último item é o mais forte;
  nunca três iguais); ligar trechos com **"mas"/"então"**, nunca "e depois".
- **Contador/barra na tela** (HUD) segura: profundidade, cronômetro, contagem. → A nossa contagem regressiva É um contador.
- **Curtir = satisfação** (resposta justa, "uau" no fim). **Mandar = identidade** ("manda pro amigo que…") ou utilidade.
  **Comentar** = lado para escolher. **Seguir** = promessa de continuação.
- **Hold frames:** parar a imagem quando o texto precisa ser lido; movimento quando é ação (40–55% do tempo em movimento).
- **Silêncio total no meio = convite para sair**; corte de música só antes do "uau" (8–15 quadros).

## 7. Som (especificação deles, útil para nós)
- Todo efeito com **ataque claro** (pico em ≤ 10 ms), **cauda ≤ 1 s**, e **2–4 quadros antes** da palavra/imagem que anuncia.
- Impacto em **3 camadas**: estalo + corpo + grave (40–60 Hz); um arquivo só soa "bip".
- Efeito **com fonte visível**; checar se cada um é audível na mix final (≥ 6 dB acima do fundo).

## 8. Aplicação direta no Expansão
| Regra deles | Como entra nas nossas peças |
|---|---|
| Quadro 0 = pico, em movimento | contagem/É HOJE abrem já no meio de um momento forte (nada de logo entrando devagar) |
| Contador na tela | a contagem 4·3·2·1 vira um **HUD fixo da série** (mesmo lugar, mesmo estilo em todos os dias) |
| Série reconhecível | mesmo formato, mesma música-tema e mesmo fecho em Faltam 4/3/2/1 e É HOJE |
| Pergunta aberta paga no fim | cada dia abre uma lembrança e só no fim revela "faltam X" |
| Mandar = identidade | fecho com "manda pra quem vai com você" (story/WhatsApp), não "comente" |
| Replay | fim emendando no começo quando der (o último quadro chama o primeiro) |
| Gancho primeiro | aprovar os 3 s iniciais antes do resto (prévia curta para o Guilherme) |
