# Packs de design (uso próprio)

Vindos de `D:\DESIGNER` do Guilherme (via túnel). Aqui ficam **cópias de trabalho** (lado maior 1600 px, JPEG q82);
os originais em alta continuam no PC.

Licença Resource Boy: uso pessoal e comercial liberado em artes; **proibido redistribuir os arquivos soltos**.
Por isso o repositório deve continuar privado.

Folhas de miniaturas com o nome de cada arquivo: `_miniaturas/` (gerar de novo com `python3 packs_miniaturas.py`).

## Overlays de luz — usar em modo Tela (Screen)

Todos em fundo preto: em modo tela/screen o preto some e fica só a luz.

| Pasta | Qtde | O que tem | Bom para |
|---|---|---|---|
| `Resource Boy - Light Leak Overlays` | 250 | vazamentos de luz desfocados; maioria laranja/âmbar/vermelho, alguns verdes, azuis e rosa | luz quente vindo de um canto, clima de palco/fim de tarde, unificar a cor da arte |
| `Resource-Boy-Lens-Flare-Overlays` | 205 | flares anamórficos (linha horizontal com ponto de luz); dourado, branco, azul, vermelho, verde, roxo | brilho atravessando o título, ponto de luz atrás da pessoa |
| `Resource Boy - Fireworks Textures` | 250 | fogos de artifício reais sobre preto; dourados, vermelhos, multicoloridos | culto de celebração, aniversário, ano novo, Vigília, CONEX |

Sugestões rápidas:
- Luz quente lateral: light leak 001, 007, 009, 026, 031, 049, 084
- Luz âmbar de cima: 068, 069, 078
- Flare dourado: 02, 08, 100, 101, 112, 120, 141
- Flare azul (combina com azul-marinho): 05, 103, 117, 127, 146
- Fogos dourados discretos: 01, 04, 06, 104, 121, 130, 168

## Fumaça, névoa e poeira — usar em modo Tela (Screen)

| Pasta | Qtde | O que tem | Bom para |
|---|---|---|---|
| `Resource Boy - Smoke Textures` | ~228 | fumaça em fios/volutas, branca sobre preto | atmosfera de palco, fumaça subindo atrás da pessoa ou saindo do título |
| `Resource Boy - Fog Textures` | ~200 | névoa/nuvem baixa, faixa larga horizontal | névoa no chão do palco, base da arte, separar a pessoa do fundo |

(O pincel `.abr` do Photoshop ficou de fora: não dá para usar aqui.)

## Texturas

| Pasta | Qtde | Modo | Bom para |
|---|---|---|---|
| `Resource Boy - Grunge Textures` | ~250 | Tela (manchas brancas sobre preto) | desgaste e poeira por cima da arte inteira, letra com textura |
| `Resource Boy - VHS Textures` | ~100 | Tela / Sobrepor | ruído de TV, chiado, faixas de glitch (arte jovem/retrô) |
| `Resource Boy - Black Paper Textures` | ~48 | Sobrepor / Luz suave | papel escuro com vinco e dobra, fundo preto com "matéria" |
| `Resource Boy - Crumpled Paper Textures` | ~100 | Multiplicar / Sobrepor | papel amassado, cartaz colado na parede |
| `Resource Boy - White Paper Textures` | ~56 | Multiplicar | papel claro sutil, artes de fundo claro |

## Fontes (`pack-fontes-photoshop/Fontes/`, licença OFL — livres)

Anton, Archivo Black, Bebas Neue, Cinzel, Cormorant Garamond, DM Sans, League Spartan, Montserrat, Oswald.
Instaladas no sistema da sessão para o render funcionar sem internet (`~/.local/share/fonts`).

## Acervo pessoal do Guilherme (2021–2026)

| Pasta | Qtde | Destaques úteis |
|---|---|---|
| `Pessoas em igrejas` | 16 | **o mais valioso**: fotos de culto/louvor (mãos levantadas, multidão, palco com luz, oração com Bíblia). Ótimas como fundo escurecido |
| `Background` | ~189 | fogo (`desktop-wallpaper-black-fire`), bokeh dourado (`21-212780…`), luzes vermelhas desfocadas, universo roxo, raios de luz na água, estrada ao pôr do sol, madeira, papéis brancos, grunge azul |
| `Elementos` | ~127 PNG | Bíblia aberta (`pngwing.com (24)`), cálice e pão (Santa Ceia), coroa de louros dourada, trigo, raios de luz (`pngwing.com (22)`), poeira/terra (`19–21`), corrente, bússola, chamas, balões, círculos de pincel, splash |
| `Fontes/extraidas` | 67 arquivos | Bride, Silvester, Renatta Signature, Deligante Smithasa (manuscritas), Belgium Victory, Storm Gust, Speedway, Nexa Rust (trial), Organic Relief |

Cuidados:
- Vários fundos têm **marca d'água** de banco de imagem (depositphotos, dreamstime, CanStock, pixers) — não usar em arte final.
- Fontes "Demo / Trial / FreeVersion" (Nexa Rust, Demiela, Blackish) costumam ser só para uso pessoal; evitar em arte de cliente.
- Muitos elementos são clipart (placas, ícones, camiseta) — pouco úteis para o estilo das referências.
