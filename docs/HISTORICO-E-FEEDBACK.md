# Histórico das artes e feedback do Guilherme

## Culto 17/10/2026 — "Do processo ao propósito" (Ketley Sara, Gn 37:23,24)

| Versão | O que era | Feedback |
|---|---|---|
| HTML v1–v2 | roxo/dourado, foto com fundo | pediu tirar o fundo da pessoa e olhar as referências |
| v3 | fundo rico (fumaça, flares, silhuetas) | "logo com caixa branca gigante", fundo "sem sal" |
| v4 | colagem papel rasgado clara | "muito com cara de IA" |
| v5 | colagem com pinturas de domínio público | "palavras por cima da cabeça sem sentido", "ficou simples demais" — não gostou |
| **final** | estilo Vigília escuro, faixa vermelha, fotos dele de fundo (louvor + Bíblia) | aprovada com ajustes: tirar "Texto base", centralizar "NOVA CONTAGEM", tratar a pessoa (cor/borda) |

Arquivo: `processo-ao-proposito-feed-1080x1350.png` (`flyer.html`).
Tema 1920×1080 fundo preto: `tema-processo-ao-proposito-1920x1080.png` (`tema.html`) —
primeira tentativa com contorno "adesivo" foi reprovada: **fiel ao original**.

## Culto 14/11/2026 — Culto Expansão sem tema (Preletor Vitor)

| Versão | Arquivo | Feedback |
|---|---|---|
| base HTML (vermelho) | `culto-14nov.html` | "mesmo layout do anterior, sem inovação" |
| HTML v2 azul/dourado | `culto-14nov-v2.html` | "abaixo do nível das referências" |
| HTML v3 palco + faixa dourada | `culto-14nov-v3.html` → `culto-expansao-14nov-feed-1080x1350.png` | usada como final provisória; ajustes: Bíblia na frente, braço (fade virou "sem braço" → escurecer na sombra), endereço com bairro, "Preletor" |
| crítica geral | — | "parece Canva; referências parecem Photoshop/Illustrator" |
| composto v1 | `compor_vitor.py` | "poucos elementos e exagerado" |
| composto v2 | `compor_vitor_v2.py` | "melhorou, menos exagerado, mas simplificou demais" |
| composto v3 | `compor_vitor_v3.py` | "mais exagerada; insistindo no mesmo fundo; você vê o problema e não corrige" |
| v4 amarela gráfica | `compor_vitor_v4.py` | "mais desenvolvida, mas sem hierarquia, fundo não chama atenção, regrediu a Canva" |
| **v5** | `compor_vitor_v5.py` → `culto-expansao-14nov-v5.png` | **"achei melhor"**; fontes ainda fracas → próximo passo é lettering moldado |
| v6 do zero | `compor_vitor_v6.py` → `culto-expansao-14nov-v6.png`; direção em `docs/direcao-arte/2026-11-14-vitor-v6.md` | **"o pior de todos"**. Ranking dele: v5 amarela e a "versão 2 do início" disputam o 1º lugar; v6 por último |

## Ranking do Guilherme (14/11)
1º/2º: **v5 amarela** (`culto-expansao-14nov-v5.png`) e a **"versão 2 do início"** (confirmar qual:
provavelmente `culto-expansao-14nov-v2-feed-1080x1350.png`, azul-marinho e dourado).
Último: **v6** (P&B + lettering de letras crescentes) — não repetir essa direção.

## Lições consolidadas

Ver `docs/DIRETRIZES-DESIGN.md`. Resumo: hierarquia; lettering moldado; fundo rico porém sutil;
pessoa integrada; corrigir antes de entregar; redesign é mudar o conceito.

## Cantina 28/11 (story)
| Versão | Arquivo | Feedback |
|---|---|---|
| v1 fundo escuro + 3 etiquetas | `cantina/cantina-28nov-story-1080x1920.png` | **"parece Canva básico; você tem 6 GB de packs e não usou"** |
| v2 anúncio de lanchonete | `cantina/compor_cantina_v2.py` → `cantina/cantina-28nov-story-v2.png` | usa papel amassado, grunge amarelo, fogo, faíscas, pincelada, título 3D, selos de preço |

Lição: **usar o acervo/packs de verdade** (texturas, pinceladas, fogo, faíscas) em toda peça; peça "limpa" demais = Canva.
| v2 + endereço | idem | **"sem hierarquia, tudo se confundindo"** (selos e data por cima da comida, tudo competindo) |
| v3 por zonas | `cantina/compor_cantina_v3.py` → `cantina/cantina-28nov-story-v3.png` | título → comida (sem texto por cima) → cardápio em painel → data + endereço |

Lição: em peça com muita informação, **separar em zonas** (cada uma com uma função) e nunca pôr texto sobre o produto.
| v3 por zonas | — | **"agora está confusa"** (4 lanches sobrepostos + anel de fogo + faíscas na mesma zona) |
| v4 | `cantina/compor_cantina_v4.py` → `cantina/cantina-28nov-story-v4.png` | só o combo (cachorro-quente + refri) em destaque; cardápio com miniatura de cada item |

Lições: no centro, **um herói só**; itens secundários entram como miniatura ao lado do preço.
Técnica: sombra suave precisa de margem (senão o desfoque é cortado na borda da imagem e aparece um retângulo).

## Vídeo "É HOJE" (Expansão Camp, 4/12) — v2, 30/11
Arquivos: `camp/hoje/` (direção em `PESQUISA-E-DIRECAO.md`; saída em `camp/hoje/saida/e-hoje_v2_*.mp4`).

Feedback do Guilherme (01/12): **"ficou uma porcaria… não vi nada de mais, nada extraordinário, vídeo confuso.
Você realmente fez um plano pra esse vídeo?"** (antes, sobre a v1: "dá pra fazer no KineMaster").

Diagnóstico honesto (o que deu errado):
- O "plano" foi uma lista de **efeitos** (3D rastreado, texto atrás das pessoas, queima, 2,5D), não uma **história**:
  faltou a pergunta "o que a pessoa tem que sentir em cada segundo?".
- **Cinco linguagens visuais em 34 s** (drone 3D, close CG, louvor com texto, gincana em cortes, foto 2,5D, cartela) → confuso.
- **Material fraco usado demais**: clipes de celular à noite e vídeos de 464–848 px recortados para vertical
  (a gincana 2024 vira ~270 px de largura) em ~20 cortes. Efeito em cima de imagem ruim continua imagem ruim.
- Não houve **storyboard/animatic aprovado** antes de renderizar; a revisão foi por folhas de quadros parados,
  sem assistir em movimento com som.
- O close em CG das letras "em brasa" ficou com cara de 3D genérico; o gancho no drone precisou de "dia para noite".

Regras para o próximo vídeo:
1. **Auditar o material antes do conceito**: listar cada clipe com resolução, nitidez e o que mostra; usar só os
   6–8 melhores. Se não houver material bom, o vídeo é de tipografia/design, não de "montagem de tudo".
2. **Uma ideia, uma linguagem visual**, do começo ao fim.
3. **Roteiro + animatic** (quadros-chave na música, sem render pesado) → aprovação do Guilherme → só então produzir.
4. **Menos cortes, planos mais longos**; texto só onde diz algo que a imagem não diz.
5. Revisar **assistindo o vídeo com som**, não só por quadros.

## Faltam 2 (02/12) — feedback
Guilherme: "tire essas duas fotos (y138 cantando e y226 o homem orando), sem motivo em específico… e tem bastante foco
em pessoa solo, lembra de todas as regras?"
- Erro meu: a seção ORAR inteira era de rostos sozinhos (y226, y225, y224), contra a regra **pessoa sozinha só no
  microfone/instrumento**. Trocado por grupos orando (a043, a044, a019); y138 → grupo cantando (y077).
- Regra prática antes de qualquer seleção: passar foto por foto perguntando "tem mais de uma pessoa em destaque, ou a
  pessoa está no microfone/instrumento?". Close de rosto solo, mesmo emocionante, não entra.
- **Miniatura no quadro 0 funcionou** (print do Guilherme, 02/12: vários contatos postaram no Status e todos aparecem com
  o "2" laranja). O WhatsApp usa o 1º quadro como miniatura do Status. Lição de layout: na lista de Status a miniatura
  é cortada em cima e embaixo, com a foto do contato no canto de cima à esquerda e o nome embaixo; **o elemento que
  identifica a peça tem que ficar no centro** (aqui o "2"). FALTAM/DIAS nas bordas ficam cobertos e tudo bem.
  Fazer igual nas próximas: `camp/contagem/faltam2/thumb.py` + troca só do quadro 0.

## Faltam 1 (03/12) — v3 "Véspera"
- v2 (mergulho) recusada: "está muito igual, mesmas frases, transições quase iguais? Vai fazer música própria?" →
  trilha própria (`compor_vespera.py`, 74 BPM, batimento), linguagem de cinema (faixas pretas + legenda serifada), cortes no batimento.
- 1ª versão da v3: "**teve muita frase**, lembra de diminuir — algo que você mesmo disse ao olhar o evento nacional?"
  (o nacional tem só 5 frases no vídeo inteiro, em mantra). Ficaram **duas**: "falta um dia." e "amanhã."; o verso sem legenda.
  **Regra:** no máximo 2–3 frases por vídeo, repetidas; deixar foto e música falarem.
- v3 → "não deu empolgação como no 2… e falo de mais efeitos visuais também" → trilha Véspera v2 (132 BPM, aprovada) e efeitos
  amarrados em cada elemento da música (pulso, chicote, tríptico, abertura das faixas, estrobo, soco, eco do texto, fresta → porta).
- v4: "esse efeito **laranja passando na tela** (flare anamórfico) ficou estranho"; "**uma foto só por muito tempo no início**";
  "faltou um pouco mais de efeito, mas de resto gostei". → sem flare; gancho troca a cada 2 batidas; prato = flash claro + cor
  separada; zoom de entrada em cada corte do refrão; micro-tranco no bumbo.
  **Regras:** nada de flare de lente cruzando a tela; nenhuma foto parada mais de ~1 s no gancho.
- v5: "**está parecendo cara de i.a., não sei por quê**". Diagnóstico: (1) só fotos paradas "animadas" com profundidade (2,5D)
  — a deformação leve é a marca de app de IA; (2) efeito em TODA batida, igual, perfeito demais (o nacional só acerta 20 de 57
  cortes na batida); (3) filtro digital empilhado (separação de cor, brilho); (4) nenhuma filmagem real; (5) trilha MIDI.
  → v6: **filmagens reais** (drone do sítio, gincana, louvor L1–L6), cortes secos, sem 2,5D, efeito forte só no refrão.
  **Regra:** priorizar vídeo de verdade; foto só em rajada; nada de 2,5D em foto como plano principal.
- "**Falo do estilo da edição, isso desde o primeiro vídeo noto algo assim**" (cara de IA em todos). Marcas do meu estilo que
  causam isso: o mesmo "filtro cinematográfico" em tudo (escuro, dessaturado, sombra azul × luz laranja, vinheta, halação);
  movimento calculado (todo plano com o mesmo zoom lento e suave); tudo centralizado/simétrico com as mesmas fontes;
  foto parada demais; trilha MIDI. → v7: **cor natural** (só nivela e dá contraste leve), sem halação, vinheta e grão quase nada.
  Pedi um vídeo de referência de "edição de gente" para calibrar o resto (velocidade, cortes no gesto, tipografia).

## O que levar no Camp (04/12) — v2
- Guilherme: usar o **áudio original do TikTok de referência** (trap cristão), não trilha própria; e pôr **erros de gravação** no final (aquele estilo comum nesses vídeos).
- v2 (`camp/levar/levar2.py` + `audio_levar2.py`): cortes nos mesmos tempos da referência (no ritmo da música), música cortada em 15,6 s (antes da vinheta do TikTok), "rebobinar" de 0,4 s, erros de gravação com som original (risadas v01, v03, óculos v02) + REC + rótulo, @ no fim. Data saiu da abertura (caía sobre o rosto).
- Atenção: música de terceiros pode ser silenciada no Instagram/TikTok; lá, o ideal é escolher a mesma música pela biblioteca do app.
- Feedback da v2: som do rebobinar um pouco alto (baixar, mas acima da música); erros de gravação altos (baixar um pouco);
  pediu **logo do Expansão Camp atrás das pessoas, como letreiro 3D iluminado na parede**; erros de gravação em
  **preto e branco estilizado, com riscos de gravação ruim**.
- v3: `letreiro.py` (recorte da parede lilás por cor + regiões grandes; logo laranja com espessura, halo de backlight
  e sombra; pessoas/objetos passam na frente). Tipografia foi para a mesa branca (texto azul-marinho, sem sombra),
  cartão creme quando a bolsa cobre a mesa. Erros em P&B: grão grosso, riscos verticais, poeira, tremida, faixa de
  tracking, vinheta; "REC" vermelho é a única cor. Áudio: erros −3 dB, rebobinar −2 dB.
- Guilherme: no final, **logo de encerramento na tela** (aparece e some) e só **depois** o erro de gravação, curto;
  depois pediu **2 erros** ("se ficar ruim eu corto manualmente").
- v4: "TE ESPERAMOS!" → fundo desfoca/escurece, letreiro grande do Camp com @ (música termina em eco) → some →
  2 erros em P&B (risada v01, óculos v02) com rótulo pequeno "● erros de gravação". 19,8 s.
- Guilherme (v4): "no início demorou muito pra elas mexerem a mão" e "o joinha no final não apareceu".
  v5: v05 começa em 1,1 s (a mão passa na câmera aos 0,9 s do vídeo); v11 começa em 1,6 s (aperto de mão + joinha
  de 14,0 a 15,2 s); logo final 15,2–16,8 s. Regra: conferir na linha do tempo do clipe se o GESTO principal de cada
  vídeo cai dentro do trecho usado (abertura e fechamento principalmente).
- Guilherme (v5): "no cobertor não dá tempo nem delas se cobrirem"; cada vídeo tem início/fim parados, mas a AÇÃO
  tem que aparecer inteira. Mandou a música original (Victin – "Me Cuida", `assets/camp/musica/victin_me_cuida.mp3`).
- v6: o TikTok começa em 24,043 s da faixa (correlação 0,62; mesma velocidade). 110 BPM, compasso começa em 0,379 s
  do vídeo; drop da música em 44,06 s da faixa = 20,02 s do vídeo. Cada vídeo ganhou as batidas que a ação pede
  (cama 6, roupas 4, Bíblia 4, higiene 6, cola/tinta 4, joinha 8); logo final entra no drop. Títulos dos itens
  ganharam cartão claro (o cobertor/roupa caindo na mesa cobria o nome). 25,4 s.
  Regra: antes de cortar, fazer a linha do tempo 4 fps de cada clipe e garantir a ação inteira no trecho.
- Guilherme (v6): "não tem efeitos sonoros" (a versão anterior tinha) e "a frase ficou em cima da Bíblia".
  v7: `sfx_levar.py` — efeitos sintetizados nos tempos do levar2 (whoosh nos cortes, pop no nome do item, baque quando
  o objeto bate na mesa, subida + impacto no logo/drop, rebobinar + bipe REC nos erros); efeitos ~3–5 dB acima da
  música na faixa de frequência deles; master −12,6 LUFS, pico < 0 dBFS. Cartão dos itens desceu para y≈1540–1760
  (não tampa a Bíblia nem o que cai na mesa).
- Rafaella (cliente, via Guilherme): "cola e tinta" são **coisas para a fantasia**; e "as meninas ficam paradas um
  tempão segurando em cima — tinha que ser de uma vez jogando pra baixo".
  v8: item 5 = "ITENS PARA FANTASIA" / "ex.: cola e tinta" (cola e tinta são só exemplo); cada vídeo entra já no movimento de descer (cama 1,35 s; roupas
  1,6; Bíblia .55; higiene .45; fantasia 1,9; joinha .65), itens com 3–4 batidas. Música entra 2 compassos depois
  (28,41 s da faixa) para o logo seguir no drop. 21,0 s.
  Regra: objeto segurado no alto parado = cortar; entrar no gesto de jogar/baixar.

### 04/12 — Edição artística das fotos (arte.py v3)
- Guilherme: "a edição tem que fazer sentido… não faz sentido uma edit onde a pessoa parece descolada da imagem…
  todos elementos, até os colocados, parecem algo realista… não um monte de camada empilhada"; "uma hora pode não caber
  usar tal coisa, tem que ver a imagem e aplicar o contexto".
- v2 (clarear pessoa + escurecer fundo + raios + bokeh) foi descartada por isso. v3 = receitas por contexto
  (palco/sol/cor), uma luz para a cena toda, light wrap, sem enfeites. Ver docs/PONTE-CAMERA.md.

### 11/12 — Santa Ceia da União (sáb 12/12, 19h) — refação do flyer do cliente
- Guilherme mostrou o flyer feito pelo cliente ("por que é ruim?"): 5 caixas com moldura, endereço mais forte que a data,
  título quebrado ("SANTA DA / CEIA UNIÃO"), 5 fontes, pastor/taça/Bíblia/trigo colados e cortados, versículo longo no meio.
- Só havia a foto do pastor recortada do próprio flyer (≈500 px, sem original): ampliada 4× com EDSR (OpenCV dnn_superres,
  modelo `EDSR_x4.pb` de raw.githubusercontent.com/Saafke/EDSR_Tensorflow) + rembg; usada PEQUENA e atrás da mesa
  (a borda da mesa esconde o corte que a caixa do flyer original fez no corpo dele).
- v3: título refeito sem letra sobre letra ("SANTA CEIA" ouro / "da União" script creme abaixo) após crítica dura do Guilherme; teste 300 px ok. Lição em DIRETRIZES §9.
- v2: fumaça baixa (Fog 115/131/104, cor quente acinzentada, base em degradê) cobrindo o corpo do pastor — pedido do Guilherme ("não parecer recorte feio do nada").
- Entrega v1: `ceia/saida/santa-ceia-uniao-feed.png` e `-story.png` (script `ceia/compor_ceia.py`,
  direção em `docs/direcao-arte/2026-12-12-santa-ceia-uniao.md`).

### 19/12 — Projetor "Culto da Melhor Idade" (sáb 19/12, 9h)
- v1 (estrutura do Mulheres de Fé: tudo centralizado, flare, partículas) → Guilherme: **"muito igual ao último, quero algo melhor"**.
  Lição: projetor também é redesign — não reaproveitar o layout do anterior trocando só o texto.
- v3: Guilherme pediu SEM a foto do senhor e sem nenhuma pessoa → Bíblia aberta (acervo) numa mesa escura, no facho da janela com poeira; fotos do senhor removidas do repo.
- v2 (`projetor/melhor-idade/banner.py`): o senhor do flyer do cliente grande à direita com a Bíblia, luz de janela à direita
  (facho com poeira), ombro dissolvendo no escuro, título à esquerda ("Culto da" creme / MELHOR IDADE ouro), sem sobreposição.
  Foto só existia dentro do flyer: texto e arabesco apagados por inpainting (`fonte/senhor_limpo.png`) + rembg.
  Saídas: PNG 1920×1080, intro 5 s, loop 60 s sem emenda.

### 19/12 — Vídeo homenagem da Melhor Idade (projetor, paisagem 1920×1080, ~95 s) — `videos/melhor-idade/montar.py`
- Material: entradas das irmãs pelo tapete vermelho (celular, vertical, via Ponte Câmera), coral (WhatsApp 848×478),
  3 fotos antigas (WhatsApp, ampliadas com EDSR). Música: Mara Lima — "In memorian", editada na batida (107,7 BPM):
  intro 0–17,2 s + pré-refrão/refrão 103,2–181,5 s; o refrão (37,85 s no vídeo) abre com a irmã da flor.
- Regras do Guilherme: vídeo de ~5 s ou menos = gravação errada (descartar); das entradas, só o trecho em que a pessoa
  caminha até a câmera (corredor vazio, gente passando e cumprimentos ficam de fora).
- Pedi vertical primeiro; ele avisou: **vai passar em projetor paisagem** → perguntar o destino antes de editar vídeo.
  Vídeo em pé no quadro deitado: ao centro na altura toda + laterais com a mesma cena desfocada e escura.

### 19/12 — Fotos de airsoft do Guilherme (ele é o de vermelho) — `fotos-airsoft/`
- Pedido: "a melhor edit de foto possível… pode mudar o cenário, use toda criatividade… ultra realista… não esqueça
  da perspectiva".
- Cenário 3D próprio no Blender (PC, RTX 2060, `cenario_galpao.py`): galpão com janelas altas à direita (fachos na
  névoa, grade projetando listras), contêineres, barris amarelo/preto, luminárias; texturas REAIS Poly Haven (CC0, 2K).
- Perspectiva calculada por foto: cabeça/pés no recorte + lente 26 mm + câmera a 1,55 m → inclinação e distância
  (foto1 22°/1,0 m · foto2 21°/1,1 m · foto5 19°/1,6 m · foto7 20°/1,5 m); o 3D renderiza com essa câmera e foco.
- Composição (`compor.py`): cenário escurecido (fachos preservados), pessoa −1,2 EV + luz principal quente da
  frente-esquerda + contraluz frio da janela, franja removida, sombras de contato por pessoa, névoa no chão, grão.
- Erros da ponte a lembrar: o PC APAGA as entradas ao terminar cada tarefa → mandar tarefas que usam os mesmos arquivos
  uma de cada vez; volume de névoa não pode coincidir com o plano do chão (faixa preta).

### 12/2026 — Fotos de uma festa de 15 anos (trabalho PAGO) — `fotos-15anos/`
- 834 fotos (Canon + Nikon, via Ponte Câmera) → 276 cenas separadas a olho (`grupos.txt`) → 294 finais (`lista-final.txt`, com o ajuste
  próprio de cada uma). Fotos NUNCA vão para o git (menor de idade); entrega pelo Google Drive da conta gui, metadados originais.
- Guilherme: aprovou o estilo ("só um tiquinho artificial, bem pouquinho"); pediu cor, pessoa e rosa do vestido em destaque,
  nada falso ou colado; valsa com 2 fotos por pessoa; **"não tenho pressa… quero beleza e eficiência"**.
- Erros a lembrar: nota de foco simples premia GRANULADO (escolheu a borrada em vez da nítida) → usar `nitidez.py`
  (rosto em escala fixa, sem contar ruído) e conferir os rostos grandes; `destaque` alto em parede clara faz halo em volta da pessoa
  → 0.12; roupa clara estoura → teto por percentil.
- `editar.py` também iguala o tom de pele do álbum e ameniza luz de DJ só no rosto (parâmetro `luzrosto`).
- Guilherme perguntou se era edição "de profissional de 20 anos" → além da edição do álbum, retoque fino à mão nas ~25–30 principais
  (`retocar.py` + `retoques.json`: mancha de luz, brilho, distração, corte). Conferir SEMPRE a 100%: testa cinza, halo e contorno só aparecem assim.
- Sobre o retoque fino: **"Faz, mas a olho ainda não vi aquela coisa profissional"**. Corrigir defeito não muda a impressão geral; faltavam
  luz macia, parede discreta e profundidade. Nasceu o `visual.py` (parte do ORIGINAL, recorte birefnet-portrait, um processo por foto por causa da memória).
  Fundo só levemente desfocado: nome "Marianna" e convidados têm que continuar reconhecíveis.
- Guilherme mandou a edição dele da IMG_7400 ("ainda ficou ruim… não me leve 100% como parâmetro"): rosa magenta profundo, fundo quase preto, contraste.
  E definiu edição: **enquadramento, blur, luz, foco e até acrescentar elementos reais e fiéis, sem parecer falso**.
  → `visual.py` ganhou corte, luzes da cidade em bokeh, luzes desfocadas acrescentadas, contraluz e controle do rosa. Nunca mexer em corpo/rosto/roupa.
- Mandou exemplo (mãe no campo): flores desfocadas acrescentadas em primeiro plano. "Não é essencial, só pra completar." → op `frente` no `visual.py`:
  usa flores/folhas REAIS recortadas das fotos da própria festa (mesma luz), nos cantos, sem cobrir a pessoa. Só no ensaio.
- 7363 com flores e 7400 com bokeh: **"Ficou dahora. Não sei se o desfoque ficou 100%, mas está ótimo"** → desfoque trocado de gaussiano para disco de lente,
  menor perto dos pés. Álbum: ensaio parte do original (visual completo); festa parte da versão aprovada (`leve=1`: pessoas iguais, só o fundo acalma).
  Usar o visual completo na festa estourou parede e brancos: não repetir.
- "Igual vc colocou as flores naquela foto lá" → flores do jardim em primeiro plano também na 7364, 7367 e 7369 (composição diferente em cada).
- **"Vc está preso num loop de só obedecer, mas não ter criatividade… mais fotos, mais tipos de coisas"** → propor conceitos por conta própria, não repetir o último exemplo.
  Nasceu a série "Especiais" (`criativas.json`, extras: não substituem a normal): balões na frente (7271), sinuca de cinema (7382), jardim com luz de trás (7378),
  dança com parede escura (7036), abraço e beijo do pai em preto e branco (6991, 6902). Reprovado por mim: raios finos e poeira (cara de aplicativo).
- **"Pode criar mais, use toda a criatividade… quando for preto e branco, deixar duplicado, um com cor e outra tratada pra preto e branco"** → regra: P&B SEMPRE em dupla com a colorida, mesmo corte (`nome.JPG` + `nome_PB.JPG`).
  Série com 18 cenas / 29 arquivos em `criativas.json` (campo `foto` = arquivo de origem). `seletiva` = só o buquê em cor. Descartadas: entrada (6987, tremida), salão (7029), saia e tênis.
  Manchas de luz do DJ tiradas em 7139 e 7154 (`retoques.json`), também na versão normal.
- **"Uma pessoa aleatoriamente colocada em preto e branco não faz sentido… não tem nem aniversariante nem nada"** → especial precisa de história: a aniversariante ou um momento dela com alguém. Convidado sozinho fica só na versão normal.
  Saíram avo_retrato (cor e P&B) e pai_espera_buque (P&B do pai sozinho). Também apareceu no chat a imagem de um flyer antigo: era arquivo velho de rascunho aberto por engano na conferência.
- **"Não é só estar com filtro preto e branco… o rosto pode ficar totalmente liso"** → P&B tratado (`preto_branco` em `visual.py`, regulado por foto no campo `pb`):
  menos vermelho na mistura (é ele que alisa a pele), claro da pele/roupa segurado à parte, poro e volume reforçados, grão só fora da pele.
  Não escurecer a pele de ninguém no processo. Flash estourado no original não tem textura para recuperar.
- **"Está tudo profissional agora, tudo mesmo?"** → não estava: na conferência de perto (`rv.py`, 474 rostos) o escurecer/desfocar do fundo deixou halo e parede "rasgada" em volta de cabeças e borrou rosto (7132, 7181, 6871, 6943, 6949…).
  Correção: fotos da festa com `inteira=1, desfoque=0` (foto tratada por igual, sem recorte). Regra: nunca dizer "revisado" olhando só miniatura.

### Marianna — correção depois de "está tudo profissional agora, tudo mesmo?"
- Revisar só miniatura não vale: olhar os rostos de perto achou halo em volta das cabeças. As 190 fotos da festa foram refeitas com `inteira=1, desfoque=0` (sem recorte).
- `olhos.py` + `olhos.json`: olho vermelho só nos olhos confirmados a olho (o automático pinta pálpebra).
- `manchas.py` + `manchas.json`: tira a cor da luz do DJ do rosto. Em 7059, 7062, 7071 e 7012 ficou artificial, então a luz original foi mantida.

### Marianna — "toda vez eu aqui reiterando pra melhorar" / elementos profissionais
- Não devolver decisão a cada passo: ele quer que eu corrija até ficar profissional e só volte com o resultado conferido.
- `acabamento.py` (segunda etapa): neutraliza a parede amarela **pela cor da parede**, não por recorte da pessoa (recorte dá halo); sobe a luz do rosto; cortes escolhidos olhando, em `acabamento.json`.
- Pesquisa de elementos: limpar distração antes de adicionar; elemento só em 3–5% das fotos, já fortes, com algo que existia na festa (flor da trepadeira, luz da cidade). Luz precisa de fonte visível. Evitar raio de luz, confete, borboleta, glitter, pétala, vestido voador.
- Por isso saíram as bolas gigantes da sinuca, o clarão do jardim e metade das flores da 7367.

### Marianna — "as fotos individuais dela no final quero o máximo de capricho" + envio
- 27 fotos individuais do final tratadas uma a uma (`retrato.py` + `retratos.json`: cada foto com seus ajustes), `pontuais.py` para 4 consertos e `especiais.py` para 3 especiais.
- Erro achado na revisão: a correção da parede amarela pegou pele (perfil da senhora na 7187 ficou cinza). Sempre conferir rosto encostado na parede depois do `acabamento.py`. Mesa/objeto claro na frente da parede entra em `mesa`.
- Limites que ficaram: 6732, 6963 e 6987 têm tremido da câmera; luz colorida do DJ em 7059, 7062, 7071 e 7012; camisa mostarda na 7046 puxou para bege na borda.
- Envio ao Google Drive pelo conector: máximo de ~7,5 MB por arquivo. Das 326, 319 subiram com tamanho igual ao daqui; ficaram fora 7012, 7205, 7215, 7223, 7237, 7253 e 7311 (decisão do Guilherme). Da próxima vez, conferir o tamanho antes de começar.
- **"Deixa o nome original dos arquivos"** → no Drive as Especiais foram renomeadas para o número da câmera: `IMG_6902_especial.JPG` e `IMG_6902_especial_PB.JPG` (origem de cada uma: campo `foto` do `criativas.json`; `bolo_baloes` = 7271). Nunca inventar nome em entrega de foto.
- Elementos acrescentados na versão final: flores do próprio jardim na 7363, 7364, 7367 e 7369; balões da própria festa na 7271 especial.

### Marianna, rodada "o brilho estourou" (suave.py e ambiente.py)
- **Feedback:** "o brilho estourou, nao vejo que foi um profissional". Causa: tres edicoes empilhadas, cada uma somando contraste e cor. **Regra:** uma revelacao so, a partir da original, e pele conferida em 100% ao lado da original.
- Fotos **sem pessoas** (bolo, mesa, lembrancinha, jardim): pode exagerar, desde que nao pareca pintura. A primeira versao ele achou que "quase nao deu pra notar"; a aprovar a versao forte (`ambiente.py`).
- **Luzinhas de bolinha desenhadas: "extremamente artificial".** Nao usar. Elemento so de coisa real da propria festa (flor do jardim, balao da decoracao), desfocado, em cacho cheio saindo pela borda e onde faz sentido. Mancha solta parece defeito.
- No maximo 4 ou 5 processos em tamanho cheio ao mesmo tempo: com 7 a memoria estourou e o lote parou no meio.

### Fotos 15 anos: a debutante sozinha, uma por uma
- Pedido: "um carinho especial... do maior nivel possivel" e "nao use script, edite uma a uma". Feito em `fotos-15anos/mao/f<numero>.py`:
  36 fotos, cada uma com corte, luz e fundo decididos so para ela, sempre a partir do ORIGINAL (nunca por cima de edicao antiga).
- Elementos: flores do proprio jardim em 11 e baloes da propria festa em 1. Nunca desenhar bolinha de luz.
- Erros que eu mesmo corrigi: dessaturar a parede apaga o dourado dos baloes; desfocar o fundo de corpo inteiro embaca a coroa
  (conferir a coroa em tamanho real); o vestido e rosa, nao coral (parametro `vestido` do suave.py).
- Sinuca: pano da mesa volta a verde, parede sem manchas, corte sem a frente marrom da mesa.

### Fotos 15 anos: vestido em destaque e sinuca (retorno do Guilherme)
- **"A cor do vestido dela não destaca, eu falei isso a várias mensagens."** Erro meu: devolvi o rosa apagado do original.
  Regra permanente: o vestido dela é o que mais chama atenção em TODA foto (rosa puro puxando para magenta, vivo e luminoso),
  corpete inteiro e uniforme, nunca só a saia. `fotos-15anos/vestido.py` é o último passo de toda foto.
- **Sinuca: "o fundo está feio, dá pra melhorar bastante coisa"**, com uma edição dele de referência: parede em cinza neutro e claro,
  vestido rosa profundo, mesa verde. Parede amarela vira fundo de estúdio cinza (`Foto.neutro` em `mao.py`).
- Lições técnicas: rosa vaza para dedos, braço e rosto se a pele não for separada (`pelemap.py`, um mapa por foto);
  separar a pessoa ao lado com retângulo deixa corte reto na saia: desenhar o contorno (`vestido.json`);
  roupa rosa de convidado, cabelo, buquê e bolo ficam de fora. Conferir sempre de perto, foto por foto.
- Mancha rosa na cabeça do pai (6902) só aparecia no tamanho real. Antes de entregar, rodar `fotos-15anos/conferir_rosa.py` nos arquivos finais
  e olhar cada recorte; as áreas a poupar entram em `fora` no `vestido.json` / `vestido-especiais.json`.
- **"Mas vc mexeu em tudo né? Não só na cor do vestido. Veja literalmente todas as mensagens."** Reler o histórico inteiro antes de dizer que está pronto.
  Tinham ficado para trás: convidados com edição quase invisível (`convidados.py`) e o par colorida + preto e branco tratado das especiais (`pb.py`).
  Clarear rosto sem mudar o tom de pele; roupa clara nunca estoura.

### Fotos 15 anos: cor e contraste (23/12/2026)
- Guilherme: "a saturação ficou um pouco inferior, a cor ficou um pouco mais fraca". Ele tinha razão: ao tirar o brilho estourado, o preto virou cinza e a cor caiu em 200 das 295.
- Correção em `contraste.py`: mede preto e cor de cada foto contra a versão anterior e devolve o que faltou, sem mexer em vestido, pele e roupa clara.
- Regra dele para trocar entrega: **só troca se a nova for melhor que a antiga**. Comparar lado a lado com o que o cliente já tem, não só com a original.

- **Rosto (23/12/2026, conferência final):** as médias gerais estavam boas, mas os rostos tinham ficado chapados e sem calor perto da versão do Drive.
  Só apareceu comparando rosto a rosto, em recorte. `contraste.py` agora devolve luz (`luz_rosto`) e volume/cor (`vida_rosto`) da pele. Nas fotos dela sozinha, editadas à mão, o reforço não roda.
  7137, 6728 e 6738 ficaram com a versão antiga porque ela ganhava ("se ficar melhor, troca; se não, não troque").

- **Sinuca, contorno do cabelo:** a parede trocada deixou um borrão escuro em volta do cabelo em 7381, 7382 e 7390. `halo.py` refaz a faixa com o fio nítido da foto original.
  Ao trocar fundo, olhar sempre a borda do cabelo ampliada antes de entregar.
- **Google Drive:** ao enviar foto, usar `disableConversionToGoogleType: true`; sem isso ela pode virar documento de texto. Conferir tipo e tamanho na resposta.

### Fotos 15 anos: "como você ainda acha problema se eu pedi várias vezes?" (23/12/2026)
- Guilherme cobrou, com razão. Erro de método: eu conferia defeito (cor, borda, brilho, metadado) e contra a minha própria versão anterior, nunca contra trabalho de fotógrafo de verdade.
  "Sem defeito" não é "profissional". **Antes de dizer que está pronto: pôr as fotos ao lado de referência real do mesmo tipo de luz e perguntar se parece do mesmo nível.**
- Referência certa para esta festa: casamento à noite com flash direto. Preto real, fundo caindo para o escuro, luz concentrada nas pessoas, uma paleta só.
- `clima.py`: separa parede de decoração; parede cai e perde o chapisco, decoração e número 15 continuam vivos, pessoas ganham volume. Teste em 6 fotos (6928, 7276, 7040, 6998, 7282, 7369).
- Flor desfocada no canto só vale onde há planta florida atrás. Em 7353, 7369, 7370, 7373, 7379, 7398 e 7400 parece borrão: tirar.
- Guilherme sentiu falta do detalhe que saiu com o corte da 7369: **não tirar elemento, refazer melhor**. `flor.py` recorta a flor em resolução cheia, com desfoque leve e o tom das flores de trás.
- Em `clima.py`, `fica` mantém aceso o balão claro ou transparente que a parede escura engolia.

### Fotos 15 anos: referências do Guilherme e luz construída (24/12/2026)
- Ele mandou 15 antes e depois (`referencias/edicao-foto/`). O recado: edição é **construir luz e clima**, não corrigir.
- `luz.py`: fonte com origem, feixe, contraluz na borda das pessoas, fundo quente contra frio e pétalas reais do jardim em várias distâncias. Teste: 7399, 7114, 6991 e 7286.
- Aprendido: névoa forte vira nuvem suja; pétala grande e vermelha parece colagem (pequena e no rosa do vestido funciona); pétala nunca encosta em rosto ou coroa; cabelo se recorta pela foto original.
- **"Ficou estranho, parece ambientes separados."** (24/12) Pessoa com uma luz e fundo com outra = recorte colado. Regra: **um campo de luz e uma cor para a foto toda**.
  A parede encostada na pessoa recebe a mesma luz que ela e cai aos poucos numa elipse larga (não seguir a silhueta: vira aura). Sombra roxa com luz dourada também separa.
- **Valsa:** o foco é quem dança. Convidado do fundo escurece junto com a distância, mas continua inteiro (nunca virar mancha de parede). Em grupo posado, todos são principais.
- `cenario.py` (SegFormer ADE20K, roda local) diz o que é parede, pessoa, teto e piso.
- **"O mesmo efeito de flor caindo em várias fotos não faz sentido. Nessa fica legal."** (24/12) Pétala só na 7399. Efeito é de UMA foto: cada especial tem a própria ideia, tirada da cena (neon do 15, lâmpada do deck, fumaça da valsa, luar, sinuca).
  Vale também para a flor desfocada no canto (estava em 11 fotos dela e em 3 de ambiente): saiu das repetidas.
- Luz sem lâmpada visível não pode ter brilho no ar: vira "bolinha de neblina". Só ilumina parede e gente.
- Revisão das 264 fotos com `clima.py`: fundo que já é escuro não escurece de novo, noite externa mantém o azul, e luz laranja na parede não vira mancha. `clima-fora.txt` lista as fotos sem pessoas, que ficam como estão.
- Especial só entra se ganhar de verdade: 7382, 7324 e 7159 saíram da luz construída (ganho pequeno, cabelo menos nítido).
- **Luz construída sem recortar ninguém:** recortar e recolar a pessoa deixava o cabelo esfumado em tamanho real. `luz.py` agora mantém os pixels da foto e só muda a luz por cima. Conferir sempre cabelo e coroa em 100%.
- Super álbum: 295 fotos (264 com `clima.py`, 31 de ambiente) e 36 especiais (21 em cor, 15 em P&B). Pétala em P&B parece sujeira: a 7399 fica só em cor.

### Fotos 15 anos: "você olhou foto por foto ou passou por cima?" (25/12/2026)
- Guilherme achou o buquê da 7129 borrado e o contraste "no limite". Verdade: a revisão tinha sido em miniatura, 12 por folha. **Nunca dizer "olhei uma por uma" sem abrir cada foto sozinha, grande.**
- Medido contra a original: contraste +30%, cor +31%, preto chapado +10 pontos. Causa: 6 edições empilhadas. É por isso que o progresso "desmanchava".
- Regra nova: `unico.py`, **um passe só a partir da original**, com teto (contraste 1,10; cor 1,14; preto +0,02) e **sem desfoque artificial**. Nada se empilha em cima; ajuste por foto vai em `unico.json`.
- Ele não tem pressa nem limite de esforço: capricho vem antes de rapidez.
- Mesmo dia: "fotos de ambiente sem ninguém pedem edição extremamente profissional" e "pessoas de fundo ainda estão bem destacadas". Ambiente: `cenas.py` + `cenas.json`, uma receita por foto. Fundo com convidados recua (mais escuro, menos cor), sem borrar.
- **Não corrigir um pedido desfazendo outro**: antes de mexer, reler o que ele já pediu sobre aquele tipo de foto.
- **Entregue (25/12):** pasta nova no Drive, "15 anos Marianna - ÁLBUM NOVO", com 295 fotos e a subpasta "Especiais" (36). Conferido arquivo por arquivo contra os locais: nomes e tamanhos iguais, nada faltando nem repetido. "SUPER ÁLBUM" e "FINAL" (edições antigas) continuam lá até o Guilherme autorizar apagar. Falta ele decidir se as 5 da pasta "Dúvida" entram.
- **26/12, "as fotos dela sozinha no final do evento, você não colocou elementos":** verdade. Das 27 fotos dela sozinha (7353 a 7400), só 4 tinham versão com elemento. Criado `elementos.py`: um elemento por cenário, atrás dela e iluminando o lugar (vagalumes, varal de lâmpadas, pisca na trepadeira, lanternas de papel, luminária da sinuca, céu estrelado). Neblina baixa foi testada e descartada: vira borrão. Seis amostras enviadas, aguardando aprovação.
- **26/12, sobre as seis amostras de `elementos.py`: "Não ficou bom. Falo da adição de flores e coisas que condizem."** Objeto desenhado (lâmpada, lanterna, luminária, estrela) está reprovado: `elementos.py` fica só como registro. Elemento certo = **flor de verdade e tema da festa** (rosa, borboletas do bolo). Criado `flores.py`: trepadeira da 7367, cachos da 7365/7369 e borboleta da 6822, recortados das próprias fotos. Raio de luz em todas também foi descartado (vira carimbo). Quatro amostras enviadas (7400, 7373, 7358, 7355), aguardando aprovação.
- **26/12, sobre as quatro amostras de `flores.py`: "essa foi a edição mais estranha que eu vi na minha vida."** Reprovadas. Flor recortada e posta em foto de flash à noite parece colagem, mesmo sendo flor real e com recorte limpo. **Não fazer terceira tentativa no escuro**: só mexer de novo com uma imagem de exemplo dele. Nada disso foi para o Drive.
- **26/12, "no baile teve pessoas que não apareceram dançando e têm foto":** conferidas a valsa e a pista (6990 a 7199 e DSCN) contra o álbum: os 11 pares estão no álbum, com 2 fotos ou mais cada. Causa provável da impressão: **a Nikon (DSCN) estava ~33 min adiantada em relação à Canon**. Por nome, as 11 DSCN vão para o topo da pasta; por data, caem no meio das fotos do painel. Os pares de blazer escuro (só tem DSCN) e jaqueta de couro (quase só DSCN) somem da sequência. Corrigir a hora dessas 11 depende do ok dele, porque pediu metadados originais.
- **26/12, correção: faltava sim um par da valsa.** Guilherme mostrou print (P510, 21:40, camisa azul-escura e jeans). Essa foto NÃO está na pasta `0Marianna` nem na lista da ponte: as fotos da P510 que recebemos vão só da DSCN0695 à 0709. Pela hora corrigida (~21:07) ele cai no buraco entre a 7046 (21:05) e a 7047 (21:07). Lição: "não falta ninguém" só vale para os arquivos recebidos; numeração que começa no meio é sinal de arquivo faltando. Pedir as DSCN anteriores à 0695 (e conferir posteriores à 0709).
- **Correção (26/12):** a foto que faltava é a **DSCN0690 e está na `0Marianna`** do celular; a ponte é que não listou. A numeração interna da pasta tem até 38 lugares vazios entre os arquivos listados, bem ao lado das DSCN: devem ser fotos da P510 com data de arquivo fora do período escolhido na ponte. Ao receber uma ponte, comparar o total de arquivos da pasta com o do celular antes de dizer que está completo.
- **26/12, ponte consertada:** pasta inteira = 895 arquivos; apareceram 41 fotos da P510 nunca vistas. Entraram **13 no álbum (agora 308)**: dois pares da valsa que faltavam (camisa amarela 0688/0689; camisa azul 0690/0694), mãe (0710, 0714, 0718), convidadas sem foto no álbum (0719/0720, 0722, 0723), avó olhando para a câmera (0724) e o salão inteiro (0675). A valsa tem 13 pares, não 11. Edição pelo `unico.py` direto da original (sem edição anterior); 0675 pelo `cenas.py`. Fotos deitadas (0710, 0719, 0720) giradas pelo EXIF. Hora da P510 continua a original (33 min adiantada), aguardando o ok.

### 27/12 — Projetor "Culto Gratidão" (dom 27/12, 18h) — `projetor/gratidao/banner.js`
- Pedido a partir do print do flyer da Regiane (célula): "banner de projetor com fundo preto ou algum detalhe".
- Fundo preto, identidade do flyer (ouro, fita "culto", coroa, rabisco de pincel); só título, versículo e referência (sem hora/endereço no telão).
- O flyer dela traz "Colossenes": na tela foi corrigido para **Colossenses 3:16**. v1 saiu sem logo (o flyer não tem) → Guilherme: **"Faltou a logo da igreja"**. v2 com a IPDA oficial. Regra: projetor de culto sempre leva a logo. v3: logo **no meio, embaixo** (preferência dele).

### 27/12 — Projetor animado "Vigília da Esperança" (qui 31/12, 22h) — `projetor/vigilia-esperanca/banner.py`
- Pedido: animado, "algo mais especial, quero algo realmente bom". No meio do trabalho: **"não precisa copiar o layout do flyer de divulgação, porque nem por profissional ele foi feito"** → layout próprio.
- Conceito: a virada como luz nascendo na noite. ESPERANÇA nasce da água junto com o sol, fogos simulados refletem na água e acendem o ouro.
- **Vai em parede branca, projetor BenQ de 3600 lumens**: preto vira cinza, então letra e fogo claros e grossos. O modo `parede` do script simula isso.
- **"Fogos não sei, chama atenção demais pro projetor"** → fogos desligados (`FOGOS = False`). Ficam amanhecer, água, estrelas e luzinhas lentas. Regra: tela que fica atrás do culto se mexe devagar e não disputa com quem prega.
- **"Mas é legível? Está um pouco confuso"** → brilho atrás das letras, raios, estrelas e reflexo reduzidos; sem luzes de cidade; "VIGÍLIA DA" maior, creme e com menos espaço entre letras; sombra escura isolando o título.
- Versão limpa: **"aí está meio fraco, tem que achar o meio termo"** → luz, raios e reflexo de volta a uns 60% da primeira, mantendo "VIGÍLIA DA" branca e a sombra justa em volta das letras.
- **"O reflexo está muito forte"** → reflexo das letras caiu para ~1/6 e desfocado; na água fica a luz do amanhecer.
- Vídeos finais: `saida/vigilia_1-abertura_9s.mp4` e `vigilia_2-continuo_48s.mp4` (emendas conferidas em quadro bruto). Aguardando teste no projetor.
- **29/12, sobre a versão da água: "Ficou ruim. Você já está na igreja, pra que precisa saber o nome de preletor e pastor, já que são apresentados durante o culto? E o do Culto Gratidão fez algo bom de primeira, por que do nada decai o nível?"**
  Reprovada (ficou em `reprovada/`). Lições: (1) **telão do culto: só o nome do culto e a logo**; nada de preletor, dirigente, data, hora ou endereço; (2) efeito (metal, água, raios, partículas) não substitui ideia: o que ele aprova é **lettering grande e chapado, fundo preto, desenho à mão e UM conceito**; (3) depois de duas correções no mesmo layout, recomeçar em vez de remendar.
- v2 (`v2/arte.html`, `v2/video.js`): "vigília é manter a chama acesa": o Í de VIGÍLIA é uma vela e o acento é a chama. Abertura 5 s (a vela acende e a luz revela o nome) + contínuo 24 s. Aguardando retorno.
- **29/12, Guilherme mandou um vídeo dele de 4 anos atrás ("Calvário", Pré-CONEX, 1280×720, 60 qps, 8,5 s): "veja frame a frame".** É a referência de encenação de abertura dele: contorno em luz desenha a palavra (0–1,3 s) → apagão → raio, falhas, cores → perda de foco (2,0–2,3 s) → luz esticando para o lado (5,2–5,6 s) → letra cheia fraca → impacto branco com clarão (6,1–7,0 s), a palavra recua e assenta → selo entra seco por último. Reflexo desfocado no chão o tempo todo. **Suspense, falha, impacto, descanso.** No telão ele deixava a animação voltar **de 15 em 15 minutos**.
- Sobre a v2 da vela: **"a logo ficou muito cartunesca. Não ficou ruim, mas não é só meu agrado"** → v3: sem emoji, sem cera derretida, sem risquinhos e sem "da" de pincel; letra justificada em bloco e chama realista. Arte de culto precisa agradar a igreja inteira: sóbria por padrão.
- v3 (`v3/`): `camadas.js` → `abertura.py` (fogo escreve o nome, 9 s) + `video.js loop` (24 s) → arquivo único de 15 min para deixar repetindo.
- Sobre o letreiro da v3 (Anton em duas linhas): **"a logo final ficou ruim, extremamente simples"** → v4 (`v4/letreiro.py`): letras moldadas em encaixe (VIGÍLIA DA mora no vale de ESPERANÇA), luz da chama nas quinas. Primeira tentativa trocava a cedilha por uma âncora (Hb 6:19): **"essa âncora ficou sem sentido"** → a própria cedilha se estica e sublinha a palavra. Lição: símbolo que precisa de explicação não entra; o gesto tem que nascer da letra.
- **"Você pegou as referências mesmo? Só vi referência de edição de fotos e não flyer"** → ele estava certo: a folha montada pegou só os 20 primeiros arquivos (edicao-foto) e as `ref-1..9.png` ficaram de fora. **Regra: antes de qualquer letreiro, abrir `referencias/ref-1.png` a `ref-9.png` uma a uma e olhar de fato.**
- v5 (`v5/letreiro.py`), a partir de ref-7 "Vigília do Sobrenatural" e ref-3 "Culto RGNR": corpo pesado e reto + 2 letras por palavra em caligráfico que furam a linha + "DA" miúdo + duas cores chapadas + papel gasto. Nada de bloco entortado nem ouro em degradê. Aguardando retorno.
- **"Você só focou na logo. Falta efeitos, brilhos e etc. Se ver os outros de projetor que você fez, tem diferenças"** → projetor precisa de CENA, não só letreiro no preto. Comparar sempre com `projetor/mulheres-de-fe`, `melhor-idade` e `gratidao` lado a lado: clarão com risco de luz, fundo com a igreja em penumbra, facho, poeira, ouro com textura, detalhe nos cantos.
  v5 com `cena.py`: silhuetas de mãos levantadas (acervo) em penumbra, povo com velas acesas fora de foco, névoa, raios e clarão na chama, fagulhas, luz passando nas letras, cintilos. Na abertura, a chama acende as outras velas do centro para os lados.
- **Técnica do Guilherme para projetor (regra): "as bordas da imagem deixava sem nada, tudo preto, porque quem olha não vê onde termina a delimitação; fica mais imersivo".** Toda arte de telão chega a preto absoluto (0) antes da beirada, e a luz morre de forma irregular e longa: moldura reta escurecida só troca um retângulo por outro menor. Em `v5/cena.py`: `VINH` (cena), `BORDA` (tudo), `FORA` (brilho forte da abertura).
- Correção dele sobre a borda: **"o que eu usava era diferente, ia aumentando a opacidade conforme ia aproximando do centro, mas não no modo retângulo, era mais irregular"** → máscara contínua da borda ao centro, irregular (`_mancha` em `v5/cena.py`).
- **"Só que a sua ainda dá pra perceber a limitação da borda"** → a mancha chegava com luz à ponta e um corte reto terminava. Correção: opacidade calculada em luz de tela (como no Photoshop, `** 2.2` no linear), a forma termina sozinha ~100 px antes da beirada, e cada fonte de luz (névoa, clarão, fios, reflexo) tem a sua queda. **Teste obrigatório: clarear a imagem ao extremo (`v5/prova_borda.sh`) e procurar reta ou canto.**
- **"Na parte da animação não precisa de máscara, porque aí fica estranho, só na final"** → abertura livre até 6,7 s; a máscara entra entre 6,7 e 8,5 s (`mistura(m, k)`).
- v5 final entregue (abertura 9 s, calma 24 s, arquivo de 15 min). Aguardando teste no projetor da igreja.
- **"Dá pra substituir a vela por outra coisa?" / "Faz os 3, é melhor eu vendo a referência"** → três imagens (`v5/variacoes.py`): 1 estrela da manhã com amanhecer, 2 lamparina bíblica de barro (a 1ª saiu com cara de lâmpada do Aladim: não usar bico curvo com tampa), 3 só a chama. Aguardando a escolha dele. Lição: escolha visual se oferece em imagem, não em texto.
- Escolheu a **1 (estrela da manhã)** → `v6/` (`cena.py`, `abertura.py`, `calma.py`; não depende mais do navegador): uma luz cruza o céu, para no acento do Í, quase some, volta estrela, escreve o nome; no impacto o amanhecer sobe atrás do povo de mãos levantadas. Máscara da borda só no fim.
- v6 (estrela) entregue: `saida/`; a versão da vela ficou em `saida/versao-vela/`. Aguardando teste no projetor.
- 30/12: **"Você viu que meu vídeo foi nível After Effects? Usei ele pra você ter referência do nível" / "Você tem literalmente tudo a seu dispor: qualquer programa, tempo e GPU"** → a referência era de ACABAMENTO, não só de sequência. Abertura reescrita (`v6/abertura.py`, v7): núcleo quente grosso + fio elétrico azul + brasa por dentro + riscos verticais, raios da estrela, fio que atravessa a palavra apagada, clarão que engole o nome, raios radiais, onda de choque, câmera com tranco e borrão de movimento, separação de cor e grão. Lição: quando ele manda referência de nível, comparar o acabamento em tamanho cheio, quadro a quadro, e não oferecer versão menor "que já serve".
- Abertura v7 entregue com o arquivo de 15 min. Aguardando retorno e teste no projetor.
- 30/12, sobre a abertura v7 (raios, tranco, clarão): **"Ficou top, mas olhando com olhar maduro, ficou exagerado pro altar"** → `v6/abertura_altar.py`: estrela acende devagar, linha fina de ouro escreve, a luz preenche as letras, o dia nasce; nada muda de repente. A v7 fica guardada para evento jovem (Camp, Flow, Expansão). **Regra: tela de altar é reverente. Nível de acabamento sim, energia de show não.** A referência "Calvário" era de acabamento, e de um evento jovem (Pré-CONEX).
- Versão de altar entregue em `saida/` (abertura 9 s + arquivo de 15 min); a forte ficou em `saida/abertura-forte_evento-jovem/`.
- 31/12: pedido da **contagem regressiva de 10 min** (últimos 10 s com relógio e número grande, 2026 virando 2027, feliz ano novo; "me manda prévia antes do render") → `contagem/pecas.py`: noite que amanhece em 10 min, estrela = 12 do relógio, algarismo girando, folhinhas de ouro no lugar de fogos. Prévia enviada, aguardando o OK para renderizar.
- Contagem: **"últimos 10 segundos você foi conservador com a regra de ser no altar, porque nesses 10 segundos o foco é o projetor"** → `contagem/virada.py`: número gigante, uma batida de luz por segundo, energia crescendo, virada com impacto. Regra: a sobriedade vale enquanto o culto acontece; quando a tela É o momento (virada, abertura de evento), pode ter força.
- **"Pessoas no fundo tô achando estranho pra ficar no altar"** → saíram as silhuetas; entraram nuvens do amanhecer e montes (`cena.py` em `v6/` e `contagem/`). Regra: sem gente (nem silhueta) em fundo de tela de altar.
- Sobre a contagem 2D: **"exagerou, porém não ficou bom. Parece que faltou elementos, mas ao mesmo tempo tá exagerado e não ficou um nível bom. Pode usar renderização de Blender, qualquer ferramenta. Quero algo realmente diferente"** → recomeço em 3D real: `contagem3d/` (Blender 5.3 via `pip install bpy` num venv com Python 3.13, Cycles na CPU). Um conceito: número de ouro maciço sobre pedra molhada, relógio de bronze, sol nascendo atrás; o número gira e mostra o próximo. Sem fagulha, raio nem onda. Lição: efeito 2D sobre letra plana não vira nível alto; nível vem de objeto, material, luz e reflexo.
- Vídeo do culto refeito sem pessoas no fundo: `saida/VIGILIA-FINAL_15min_deixar-repetindo.mp4` + imagem reserva.
- Sobre a contagem 3D de ouro com pôr do sol: **"Ficou aquele trem genérico que se usava muito lá para 2016, 2017. Parecia 100% cabuloso, mas hoje só parece sem graça"** → trocar de ferramenta não troca a ideia. **Proibido: letra de ouro extrudada, chanfro, pôr do sol, água refletindo, flare.** Três direções atuais em `contagem-direcoes/`: A = número é uma abertura na parede e a luz de 2027 entra por ela (Blender, `a_luz.py`); B = tipografia que estica, duas cores (`bc.html?t=b`); C = brilho granulado que sobe + serifa grande (`bc.html?t=c`). Aguardando escolha.
- Sobre as três direções: **"A estética da segunda até que ficou boa, o resto ficou genérico e bobo. Só que da segunda faltou o glamour, o aspecto de algo super profissional"** → `contagem-luxo/luxo.py`: tipografia que estica (fonte variável Anybody, sem engordar o traço), folha metálica champanhe em relevo raso sobre papel preto, um algarismo em laca vermelha, luz de estúdio correndo, régua de 60 marcas; um número espreme o outro para fora. Prévia em movimento enviada, aguardando.
- Sobre a versão de luxo: **"não gostei, tá. Olha esse aqui (a prévia da estrela com relógio), tinha impacto de verdade. Isso aqui ficou muito minimalista, ficou bem pior do que eu pensei"** → volta à estrela com relógio, em `contagem-impacto/` (`minutos.py`, `virada.py`, `render.py`): número em metal com chanfro e reflexo, relógio com coroa dentada, aro fino e arcos girando, fundo escurecido atrás do número, fagulhas finas, clarão em creme. Lição: na virada ele quer IMPACTO; minimalismo elegante não serve para esse momento.
- **Contagem de impacto aprovada** ("achei da hora, achei bacana o relógio lá atrás rodando... pode implementar"). Ideia dele para o fundo do culto: **a estrela aparece, vira o símbolo da igreja, e o céu com constelações passa atrás, com a máscara em volta ("tela infinita")**; de vez em quando uma estrela passa → `fundo-ceu/ceu.py` (abertura 10 s + laço 120 s; Cruzeiro do Sul, Órion, Escorpião; estrela cadente faz o símbolo brilhar).
- Foto de casal para cartaz (fora do repo, privada): fundo branco + PNG sem fundo, corte no 2º botão para sumir a calça. Lição: não clarear a pele; testar o recorte em branco, azul e preto; conferir borda ampliada (sombra na parede entra no recorte do cabelo).
- 31/12: **"Terminar às 17h? Se eu quiser alterar algum detalhe, vai ficar horas para renderizar? Isso é inviável"** → `contagem-impacto/rapido.py`: mesmo visual (diferença média < 0,3 em 255), ~10x mais rápido (8 quadros-chave por segundo + fusão, metal por tabela, aro reaproveitado). Regra: antes de um render longo, otimizar; ele monta projetor e som antes do culto, o prazo real é horas antes do evento.
- Sobre `fundo-ceu`: **não era isso.** O que ele quer: a MESMA tela da Vigília da Esperança; a estrela aparece, vira o símbolo, o símbolo diminui e vai para o lugar dele embaixo; estrelas passando atrás, **sem desenho de constelação**, e a estrela grande passa de vez em quando → `fundo-vigilia/fundo.py`.
- Correção: **"A estrela não fica lá em cima o tempo todo... de vez em quando dá uma passada no fundo"** → sem estrela fixa nem raios; o Í ganhou acento desenhado; a estrela grande cruza 2x a cada 96 s.
- **"Não tem uma energia em volta dos números? Achei interessante. Quanto menor o número, mais energia"** → reforçada em `virada.py`: um fio no 10, três camadas e raios até o aro no 1.
- Countdown completo entregue (15min22s, meia-noite em 10:00; dar play às 23:50) + versão leve de 30 qps. No repo ficam os trechos finais (`contagem-impacto/saida`); os 10 minutos se refazem com `rapido.py` em ~40 min. Fundo do altar: `fundo-vigilia/saida`.
- **"Não ter estrela nesses vídeos, estrela fixa"** (countdown) → estrela, raios e risco removidos também na contagem; 12 no topo do relógio; dois-pontos redondo.
- Pediu **fundo em vídeo para as músicas no Holyrics** (22h, no culto) → `fundo-vigilia/musica.py`: mesmo céu, sem nome/símbolo/estrela grande, centro escuro, laço de 96 s. Lembrar de oferecer isso junto nos próximos cultos.
