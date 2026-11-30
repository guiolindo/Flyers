# Meu Projeto de Vida 2027 (Anexo VP2-A, IPDA)

Peça anual do Guilherme (antes: 2023 e 2026 no PowerPoint). A4 deitada, **frente e verso**, com 2 cartões A5 por folha
(cortar ao meio; marcas de corte no topo e na base).

## Conceito
"Projeto" de vida = **planta de arquitetura**. A vida é a casa **edificada sobre a rocha** (Mateus 7:24):
- frente azul-marinho com grade de planta; a fachada tem **4 pilares = 4 áreas** (Saúde, Família, Finanças, Vida com Deus,
  as mesmas 4 dos anos anteriores); o ano vai no **frontão**, como data gravada em fachada; cota lateral "365 dias";
- o rodapé é o **carimbo da planta** (logo, igreja, endereço com bairro, pastor responsável);
- verso em papel claro (dá para escrever de caneta): "Faça aqui seu pedido para 2027", com linhas por área e "Nome".

## Dados (vieram da arte de 2026; confirmar a cada ano)
Igreja Pentecostal Deus é Amor · Av. VP2-A, 1885 · Nova Contagem, Contagem - MG · Pastor responsável: **Pb. Sebastião** (presbítero: "Pb.", não "Pr.").
(O arquivo de 2023 dizia "Av. VP 2, 1885"; usei a grafia de 2026, "Av. VP2-A".)

## Arquivos
- `gerar.py` → `saida/` (troque `ANO`, `END1`, `PASTOR` no topo para outro ano).
- `saida/projeto-de-vida-2027_A4_frente-e-verso.pdf`: vetorial, para gráfica.
- `saida/frente_A4_300dpi.png`, `saida/verso_A4_300dpi.png`: imagens em 300 dpi.
- Impressora de casa não imprime até a borda: na frente escura sobra margem branca. Para sangria total, gráfica.

## v2 (feedback: "parece layout base")
- Frente: **maquete 3D** renderizada no Blender do PC (`3d/blender_maquete.py`, ~6 s em teste, 300 dpi):
  casa branca de arquiteto sobre uma rocha de verdade, em cima da própria planta (`3d/planta_textura.py`),
  sol de fim de tarde. As 4 áreas viraram **anotações de arquiteto** ligadas a cada pilar (`3d/pilares.json`
  traz a posição de cada pilar na imagem).
- Verso: convite ("Escreva com calma, ore sobre cada área e guarde este papel na sua Bíblia. Em dezembro, releia e
  agradeça"), título "O que você vai construir em 2027?", **pergunta-guia por área** + linhas livres,
  "Meu versículo para 2027", nome e data.

## v3 (feedback: "falta paisagem, caminho, objetivo" + "o 3D ficou maquete básica, volte ao layout")
- **3D descartado** (pasta `3d/` fica só como registro; não usar): a maquete/paisagem em Blender não chegou no nível.
- Frente = **foto real** de estrada de terra entrando no campo (`foto/estrada_3840.jpg`, "Scenic dirt road in spring",
  Unsplash, via Wikimedia Commons, licença livre), levada ao **nascer do sol** por `foto/tratar.py`
  (céu azul-marinho → âmbar, sol no ponto de fuga da estrada, campo dourado, sombras frias).
- No ponto de fuga (o objetivo), a casa sobre a rocha em **traço de arquiteto** com o 2027 dourado, na frente do sol.
- Hierarquia: título → casa/sol no fim da estrada → versículo → 4 pilares → carimbo.

## Uso (Guilherme, 30/11)
A pessoa recebe na igreja, leva para casa, escreve e **devolve no cesto de oração** da igreja.
Convite do verso: "Leve para casa, escreva com calma e ore sobre cada área. Depois, traga de volta e deposite no cesto
de oração da igreja." (antes dizia "guarde na sua Bíblia / releia em dezembro", o que não serve, porque o papel volta para a igreja).
