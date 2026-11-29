# Expansão Camp 2026: flyer dos preletores (resumo para o vídeo)

> **Versão atual: v5**
> - **Arquivos:** `camp/saida_v5/` (script `camp/compor_camp_v5.py`). Mesmo fundo da v4, com lettering de verdade.
> - **"4·5·6":** cada número com rotação e altura próprias, a foto do louvor (y43) dentro do "4" e do "6", o "5" chapado em laranja e um contorno creme deslocado.
> - **"DEZEMBRO":** em pincel (fonte Storm Gust, do acervo do Guilherme) cruzando a base, com risco de pincel laranja.
> - **Barra de 3 dias:** "SEXTA | SÁBADO | DOMINGO".
> - **Preletores:** a função vai num chip laranja e o nome com pesos misturados (primeiro nome forte, sobrenome fino).
>
> **Versão anterior: v4 "a noite no sítio"**
> - **Arquivos:** `camp/saida_v4/` (script `camp/compor_camp_v4.py`, direção com o porquê de cada elemento em `docs/direcao-arte/2026-11-29-expansao-camp-v4.md`).
> - **Topo:** morros do sítio, imagem aérea da Tito, em azul-noite.
> - **Embaixo:** mãos levantadas no louvor do retiro (foto do Guilherme), em contraluz quente.
> - **Luz:** uma só, quente e vindo de baixo.
> - **Data:** "4·5·6" em lettering 3D, com os pontos laranja da campanha.
> - **Saíram da v3:** selo, montanhas em traço, barraca, estrelas, textos verticais e cantos.
> - **Crédito:** "Imagem aérea: Tito Filmes", porque o topo usa drone.
>
> **Versão anterior: v3**
> - **Arquivos:** `camp/saida_v3/` (script `camp/compor_camp_v3.py`, direção em `docs/direcao-arte/2026-11-29-expansao-camp-v3.md`).
> - **Lettering ilustrado da data:** números 3D com extrusão ferrugem e linha interna laranja, montanhas em traço, barraca em cima do "5" e estrelas no lugar dos pontos.
> - **Detalhes:**
>   - fio "RETIRO JOVEM —— 2026";
>   - selo redondo com barraca;
>   - textos verticais nas laterais;
>   - marcas de canto;
>   - sublinhados à mão;
>   - pino de local e ícone do Instagram.
> - **Créditos:** as fotos de fundo são do Guilherme. A Tito Filmes fez só as imagens de drone, que esta arte não usa, então **não há crédito**.
> - **Camadas:**
>   - `3_titulo`: data ilustrada;
>   - `4_informacoes`: rótulos, fio, laterais, cantos e local;
>   - `5_logo`: logo do Camp, selo e rodapé.
>
> **Versão anterior: v2**
> - **Arquivos:** `camp/saida_v2/` (script `camp/compor_camp_v2.py`).
> - **O que mudou:** fundo com fotos do retiro em duotom, nome de cada preletor junto da cabeça, data como carimbo de borracha "4·5·6 | DEZ" e **sem inscrições/contatos** (falta 1 semana).
> - **Camadas:** mesma ordem e nomes descritos abaixo. Agora as camadas `2_pessoas` já incluem os rótulos na camada `4_informacoes`.
> - **Fotos de fundo (grupo, permitidas):** `03_fotos_retiros_anteriores/y43.jpg`, `y234.jpg` e `a44.jpg`.
> - **v1 (antiga):** `camp/saida/`.


## Arquivos
| Formato | Final | Camadas (PNG com transparência, mesmo tamanho do final) |
|---|---|---|
| Story 1080×1920 | `camp/saida/story/expansao-camp-2026_story_1080x1920.png` | `camp/saida/story/1_fundo.png` … `5_logo.png` |
| Feed 1080×1350 | `camp/saida/feed/expansao-camp-2026_feed_1080x1350.png` | `camp/saida/feed/1_fundo.png` … `5_logo.png` |

**Ordem para empilhar** (de baixo para cima, tudo em 0,0):
1. `1_fundo`: sítio em duotom, sol laranja, morros, névoa e textura de papel. É opaco.
2. `2_pessoas`: os 4 preletores, com sombra e luz de recorte.
3. `3_titulo`: carimbo "4·5·6", "de DEZEMBRO".
4. `4_informacoes`: "retiro jovem · 2026", "sexta a domingo", nomes, local, contatos e crédito.
5. `5_logo`: logo do Camp no topo e rodapé com Expansão, IPDA e @.

O `layout.json` de cada pasta traz as posições, em pixels de 1080, que ajudam a animar.

**Sugestão de animação:**
1. O fundo entra devagar, com o sol subindo.
2. As pessoas sobem com desfoque.
3. O "4·5·6" entra dígito a dígito, com os pontos laranja por último.
4. As informações aparecem.
5. O logo cai com um pequeno quique.

## Fontes
- **Anton:** o "4·5·6" e títulos. Nunca esticar.
- **Instrument Serif itálico:** acentos em laranja ("de", "preletor", "local", "inscrições abertas", "sexta a domingo").
- **Inter:** textos de informação. ExtraBold nos nomes, SemiBold nos contatos e espaçado em "RETIRO JOVEM · 2026" e "DEZEMBRO".

## Cores (paleta da campanha)
| Cor | Hex |
|---|---|
| laranja | `#E2632A` |
| ferrugem | `#C8501E` |
| creme | `#F6ECDC` |
| azul-marinho | `#1D2A38` |
| quase-preto | `#0B0D10` |

O sol usa um laranja um pouco mais claro (`#F1803C`).

## Fotos usadas
- **Fundo (v1):** foto do sítio. Na v2/v3, as fotos do retiro são do Guilherme e vão sem crédito; "Imagens: Tito Filmes" só entra quando houver imagem de drone.
- **Preletores** (fotos enviadas pela Carol em 29/11, recortadas e tratadas):
  - Pr. José Fernandes (esquerda);
  - Pb. Mardem Santana (centro, no microfone);
  - Marcos Vinícius (direita);
  - **Carla:** silhueta provisória (direita, atrás), até chegar a foto.

  Arquivos em `assets/camp/04_preletores/novas/`.
- **Logo:** `assets/camp/02_logos/expansao_camp_nova_contagem_laranja.png`, sem alterar o desenho.

## Regras respeitadas
- Sem valores, sem emoji e sem distância.
- Sem tema, porque ainda não foi definido.
- Funções nos rótulos: palestra (Pr. José Fernandes), pregação (Pb. Mardem Santana), dinâmicas (Marcos Vinícius e Carla).
- Só os preletores foram recortados. Não há colagem de fotos do retiro.

## Pendências
- **Foto da Carla:** é só trocar a silhueta e rodar de novo:
  ```
  python3 camp/compor_camp.py story camp/saida/story
  python3 camp/compor_camp.py feed camp/saida/feed
  ```
- **Grafia do nome:** a Carol escreveu "Mardem" e o briefing diz "Marden". Usei **Mardem**; confirmar.
- **Títulos dos preletores:** só aparecem "Pr." e "Pb." onde a Carol informou. A Carla e o Marcos estão sem título.
