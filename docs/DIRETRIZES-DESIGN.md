# Diretrizes de design (aprendidas com o Guilherme)

Tudo aqui veio de feedback direto dele durante as artes de out–nov/2026.

## O nível esperado

"Ninguém vai olhar rapidão e já ver que é uma arte boa" é o padrão que ele cobra.
As referências (`referencias/`) são de designers que usam Photoshop/Illustrator; o resultado
precisa parecer feito lá, **não Canva**. Ele reprovou como "Canva padrão" artes limpas demais,
com fontes digitadas e caixinhas; e reprovou como "exagerado" artes cheias de efeito pronto.

## 1. Hierarquia visual (a primeira coisa)

- Um elemento dominante (título gigante **ou** a pessoa), depois data/hora, depois preletor,
  depois rodapé. Tamanhos bem diferentes entre os níveis.
- Teste: reduzida a 300 px, dá para dizer em 3 s o quê / quando / quem?
- A v4 do Vitor (amarela, gráfica) foi reprovada por **falta de hierarquia**; a v5 (título
  "EXPAN/SÃO" gigante + pessoa sobrepondo) foi a que ele achou melhor.

## 2. Título = lettering moldado para a arte

Nas referências o título nunca é só uma fonte digitada: as letras são redesenhadas e viram
quase um logo do evento.
- "Identidade": "IDEN" bloco + "tidade" manuscrito + traço que vira digital.
- "Sobrenatural": o "O" vira ícone com setas.
- "A Palavra de Deus": "DEUS/PÉS" em pincel entrelaçados à lâmpada/Bíblia em traço.
- Flow "Se Me Ion": letras viram ilustração com mãos e chamas.
- "Obreiros": faixa recortando letras; pregador saindo de dentro do título.

Como fazer aqui: transformar letras em formas (máscaras/vetor) e editar — recortar, unir com
símbolo, esticar traço, trocar letra por ícone. **Sem tema**, trabalhar a marca: o "x" do logo
Expansão é uma seta → X vira a seta amarela, letras "expandindo", corte em forma de seta,
pessoa saindo de dentro de uma letra. **Com tema**, o lettering nasce da ideia do tema.
Peça o tema sempre; ele melhora muito o resultado.

### Técnicas de lettering vistas de perto nas referências (aplicar!)
- **Letras com rotação e altura próprias** dentro da mesma palavra ("IDEN").
- **Uma letra de destaque** preenchida em outra cor (o "E" laranja).
- **Mudança de estilo no meio da palavra** ("DISCÍ**PU**LO"); **sílaba destacada numa caixa** ("EN**CON**TRO").
- **Foto dentro das letras** (máscara de recorte); **contorno deslocado**.
- **Palavra em pincel à mão cruzando** o bloco ("DEUS", "PÉS", "tidade").
- **Frase numa caixa escura com recorte** ("LÂMPADA PARA OS MEUS").
- **Função em chip/etiqueta** ("Ministração:").
- **Pictograma com significado** (barra de carregamento = adolescentes em construção, digital = identidade, lâmpada = Sl 119:105).

## 3. Fundo: presença controlada

- O fundo precisa "chamar atenção" e ter muitos elementos, **mas cada um sutil** (10–30%).
  Riqueza vem da soma de camadas discretas, não de 2–3 efeitos fortes.
- Receita das referências: **várias fotos de culto em duotom** (multidão, mãos levantadas,
  oração) mescladas com máscaras suaves; palavra da marca repetida gigante e apagada;
  cópia fantasma do preletor; retícula/halftone; grão; luz quente atrás da pessoa.
- Lens flare forte, raios brilhantes, fumaça sintética, contornos neon = "cara de IA"/exagero.
- Paleta: uma cor dominante + um destaque (RGNR âmbar/creme, Obreiros azul/laranja,
  Flow verde/bege, Expansão amarelo/preto).

## 4. Pessoa integrada, não colada

- Recorte limpo (sem franja do fundo antigo, sem véu nos cabelos), cor tratada para a cena,
  sombra de contato, luz coerente. Contorno brilhante igual em volta toda denuncia "adesivo".
- Corte da foto (mesa, braço) nunca em linha reta visível: some com degradê no fundo ou é
  escondido por elemento à frente. Fazer o braço sumir cedo demais "parece sem braço".
- A pessoa pode sobrepor o título (profundidade): cabeça na frente do pé das letras.
- Bíblia na frente da pessoa foi pedida numa arte e depois retirada no teste — perguntar.

## 4b. Todo detalhe precisa de motivo
"Detalhe" não é enfeite. Antes de pôr qualquer elemento, responda **por que ele está aqui** (informação, lugar, significado do evento). Selo, traço, ícone ou texto lateral sem motivo = reprovado como "não faz sentido / sobreposto" (Camp v3). Escreva a tabela elemento → porquê na direção de arte.

## 4c. Tratamento de cor das pessoas é obrigatório
Fotos de origens diferentes precisam de: balanço de branco, mesma exposição, mesmos pretos, cores fora da paleta dessaturadas (pele protegida) e split-tone da luz da cena. Sem isso "parece que não houve tratamento" (Camp v6). **Pele: mexa o mínimo.** Aquecer e saturar deixa amarelo ("parece um Simpson"); balanço de branco e dessaturação deixam cinza ("pele de morto"); exposição medida no corpo inteiro estoura o rosto. Faça assim: exposição medida **só na pele** (±12%), dessature só roupa fora da paleta, integre pela **luz** (contorno, light wrap, névoa, grão) e **sempre compare os rostos lado a lado com o original**. Ver `grade_person` em `camp/compor_camp_v6.py`.

## 5. Redesign e consistência

- Quando ele pede repaginação, **mudar o conceito** (paleta, estrutura, tipo de fundo), não
  reaproveitar o layout anterior com outro fundo.
- Não repetir sempre: logo topo → rótulo → título → pílula de data → rodapé. Isso é "modelo".
- Começar pela **ideia visual** (1 frase), depois o layout.

## 6. Símbolos com identidade própria

Bandeiras de países, logos de outras igrejas/ministérios e símbolos oficiais **mantêm as cores
originais**, mesmo fora da paleta da arte — quando o tema é o próprio país/instituição, o símbolo
é o assunto (ex.: Culto de Missões pelo Japão: bandeira branca e vermelha sobre o azul). Integre
com luz, sombra e posição, não recolorindo. Vermelho forte: usar em área pequena para não exagerar.

## 7. Textos

- "Preletor:"/"Preletora:" + nome. Data legível ("SÁBADO · 14.11 · 18H").
- Rodapé: setorial, endereço **com bairro**, pastor responsável.
- Versículo pequeno, alinhado ao fim do título (ex.: "GÊNESIS 37:23,24"), se houver tema.
- Não inventar slogans/rotulos ("Texto base:" ele mandou tirar; "Culto Expansão" no rótulo
  lateral foi invenção minha — evitar).

## 8. Entrega

- PNG 1080×1350 (renderizado em 2160×2700). Story/A4 só se pedir.
- PDF de render HTML fica gigante (30–55 MB): não subir; gerar só para impressão.
- "Tema" separado: PNG 1920×1080, fundo preto, só o título + logo Expansão, **fiel ao título
  da arte** (sem contorno/adesivo — ele reprovou).


## Nível de referência aprovado (1/12/2026): "Caravana Conex Nacional '23" → `camp/saida/compor_caravana.py`
O Guilherme disse: "é disso que estou falando desde o primeiro flyer, coisas nesse nível".
- Linguagem com **matéria**: spray com escorrido, papel rasgado com borda de fibra, fitas adesivas tortas, adesivo com borda branca,
  padrão de texto repetido, textura grunge por cima de tudo.
- **Título = lettering desenhado com intenção** (ex.: CARAVANA diminuindo para a direita = indo embora; riscos de velocidade;
  letras encaixadas; sombra em bloco). Fonte digitada pura ainda é "Canva".
- Informação em **blocos de alto contraste** (fita laranja + texto preto pesado), legível de longe.
- Imagem grande, **na cor da marca**, cortada pela borda (escala e tensão).
- O contrário disso ("limpo", centralizado, gradiente suave, ícones finos) ele chama de "Canva fraco".
- **Luz com fonte**: todo brilho precisa de uma fonte visível na arte e ter a cor dela (farol de LED = branco-frio).
  Vazamento de luz "decorativo" sem fonte quebra a peça; textura de desgaste nunca vai em cima do objeto principal.

## 9. Lettering nunca à custa da leitura (Santa Ceia, 11/12/2026)
"Letras sobrepostas, sem dar para ver o que está escrito… por que você está piorando a qualidade do nada?"
- Script cruzando bloco só funciona se as duas palavras continuarem legíveis **sozinhas**: cor, peso e tamanho bem
  diferentes (creme × ouro, fino × pesado). Ouro sobre ouro, mesmo peso = borrão. Na dúvida, **não sobrepor**.
- A checagem do Camp vale para TODA arte: nada de texto sobre texto; ver a arte em 300 px e ler em 3 s ANTES de entregar.
- Avaliar o resultado pela **leitura**, não pela técnica ("o entrelaçado ficou limpo" não importa se não se lê).
- Não pintar tudo da mesma cor: título, data e destaques precisam de contraste entre si (no Camp: creme + laranja).

## 10. Edição de foto: julgar contra o padrão profissional, não contra a versão anterior (airsoft, 19–20/12/2026)
"Cenário extremamente irreal, recorte ruim, não tem qualquer integração… Você olhou o que fez?"
- Cenário 3D procedural (caixas, contêineres) + pessoa recortada = maquete colada, mesmo com textura real e perspectiva
  calculada. Escuro e desfoque não escondem isso.
- A luz da foto original (frente, chapada, sala pequena) não vira contraluz de galpão com "rim" pintado: integração
  exige luz/cor do ambiente na pessoa, sombras coerentes, reflexo, pés pisando de verdade.
- Caminho que funciona: **trabalhar sobre o ambiente REAL** (limpar distrações, escurecer, fumaça real, cor de cinema)
  ou, se trocar o fundo, usar **foto real** com luz parecida. Inventar cenário inteiro sem modelo de IA = não fazer.
- Antes de entregar: comparar lado a lado com uma foto profissional de referência. "Melhorou em relação à anterior"
  não é critério de entrega.

## Projetor (telão do culto)

- **Bordas em preto absoluto** (técnica do Guilherme): nada encosta na beirada, para ninguém ver onde a projeção termina. A **opacidade vai aumentando da borda até o centro**, num degradê contínuo e de forma irregular (mancha, fumaça), nunca em retângulo nem com patamar cheio e queda só na ponta. Pronto em `projetor/vigilia-esperanca/v5/cena.py` (`_mancha`). **Só na cena final/parada**: na animação de abertura não se usa máscara (corta a força da luz); ela entra suave quando a cena assenta.
- Só o nome do culto e a logo da igreja (embaixo, no meio). Sem preletor, data, hora ou endereço.
- Letreiro a partir das `referencias/ref-1..9.png` **e** cena em volta (clarão, raios, fundo em penumbra, poeira, textura). Comparar com os projetores anteriores antes de entregar.
- Fundo escuro, letras claras e grossas (parede branca), movimento lento.
- **Tela de altar é reverente**: animação lenta e contínua, sem raio, tremor, falha ou clarão. Esse repertório é para evento jovem (Camp, Flow), nunca para vigília ou culto da igreja toda.
- **Nada de estrela/flare fixo na tela** (31/12/2026): elemento luminoso só aparece para um gesto (virar o símbolo) ou de passagem.
- **Render longo**: otimizar antes e avisar o prazo; ele precisa dos arquivos horas antes do evento.
