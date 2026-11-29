# Expansão Camp 2026: flyer dos preletores
## Composição completa + guia para o vídeo

> **Para a IA de vídeo.** Este arquivo explica como o flyer foi montado, camada por camada, para o vídeo terminar exatamente nele.
> Os arquivos estão no repositório `guiolindo/Flyers`, branch `claude/new-session-ffqecm`.
> Versão final: **v6**. Script: `camp/compor_camp_v6.py`.

---

## 1. Arquivos finais (`camp/ENTREGA/`)
| Arquivo | Uso | Tamanho |
|---|---|---|
| `instagram-feed_1080x1350.png` | post do feed do Instagram | 1080×1350 (4:5) |
| `instagram-story_1080x1920.png` | story/Reels (último quadro do vídeo vertical) | 1080×1920 (9:16) |
| `whatsapp_1080x1080.png` | grupos e conversas do WhatsApp | 1080×1080 (1:1) |

**Por que existe uma versão quadrada para o WhatsApp:** na conversa, o WhatsApp mostra a imagem cortada numa miniatura, e imagem alta (story ou feed) aparece pela metade até a pessoa tocar para abrir. A versão quadrada aparece inteira na miniatura, com todos os elementos, então quem só rola a conversa já vê data, preletores e local.

## 2. Camadas separadas (para animar)
Cada formato tem uma pasta `camp/saida_v6/<story|feed|whats>/` com 5 PNGs, todos no **tamanho final**, com transparência e alinhados em (0,0). Empilhe nesta ordem:

| # | Arquivo | Conteúdo | Transparente? |
|---|---|---|---|
| 1 | `1_fundo.png` | morros do sítio à noite, mãos levantadas em contraluz, luz quente, retícula, papel e grão | não (opaco) |
| 2 | `2_pessoas.png` | os 4 ministrantes recortados, com sombra e luz de recorte; somem embaixo | sim |
| 3 | `3_titulo.png` | lettering "4·5·6", "DEZEMBRO" em pincel e barra SEXTA/SÁBADO/DOMINGO | sim |
| 4 | `4_informacoes.png` | fio "RETIRO JOVEM —— 2026", chips das funções, nomes e local com pino | sim |
| 5 | `5_logo.png` | logo Expansão Camp no topo e rodapé (expansão, IPDA, Instagram) | sim |

O `layout.json` de cada pasta traz as posições em pixels de 1080: topo das cabeças, onde a data começa e termina, posição do rodapé.

### Posições principais (story 1080×1920)
| Elemento | Posição |
|---|---|
| Logo Camp | y 168–449, centralizado, largura 560 |
| Fio "RETIRO JOVEM —— 2026" | y 135 |
| Cabeças | Pb. Mardem y 644 (centro, maior, à frente); Marcos y 698 (direita); José y 716 (esquerda); Carla y 796 (canto direito) |
| Data | lettering y 1125 → 1610 (número + DEZEMBRO + barra) |
| Local | logo abaixo da barra |
| Rodapé | y 1726–1774 (fora da área que o Instagram cobre) |

## 3. Roteiro de animação sugerido (final do vídeo, ~4 s, 30 fps)
| Tempo | O que acontece |
|---|---|
| 0,0 s | `1_fundo` entra com zoom lento (105% → 100%), escurecido de 0 a 100% de opacidade em 0,6 s |
| 0,3 s | `2_pessoas`: os 4 sobem 40 px com desfoque saindo (8 px → 0), um após o outro, a cada 0,12 s. **Ordem: Mardem primeiro** (é o centro), depois José, Marcos e Carla |
| 1,0 s | `5_logo`: o logo do Camp cai do topo com um pequeno quique (escala 0,9 → 1,03 → 1,0) |
| 1,4 s | `3_titulo`: o "4·5·6" entra número a número (escala 1,3 → 1 com desfoque), com intervalo de 0,1 s. O "DEZEMBRO" "pinta" da esquerda para a direita, com máscara de revelação de 0,5 s. O risco laranja se desenha depois |
| 2,4 s | barra SEXTA / SÁBADO / DOMINGO: os 3 segmentos acendem em sequência |
| 2,7 s | `4_informacoes`: os chips (PALESTRA, PREGAÇÃO, DINÂMICAS) aparecem com "pop" e os nomes sobem 10 px com fade |
| 3,2 s → fim | tudo parado, só um "respiro" de luz quente subindo de baixo (opacidade ±5%) |

**Não usar no vídeo:** glitch, flash a cada batida, letra esticada, contorno grosso, "PARE DE ROLAR", emoji, lens flare ou neon. São regras do cliente.

## 4. Paleta
| Nome | Hex | Onde |
|---|---|---|
| laranja | `#E2632A` | o "5", pontos da data, chips, risco de pincel, pino, barra |
| ferrugem | `#C8501E` | sombras e duotom quente |
| creme | `#F6ECDC` | textos, "DEZEMBRO", contorno dos números |
| azul-marinho / noite | `#1D2A38`, `#465C78` | céu e morros do topo |
| quase-preto | `#0B0D10` | fundo e sombras |
| luz quente | `#FF7324` (aprox.) | brilho de baixo e atrás dos ministrantes |

## 5. Fontes
| Fonte | Uso | Origem |
|---|---|---|
| **Anton** | números "4·5·6" | Google Fonts (OFL) |
| **Storm Gust** | "DEZEMBRO" em pincel | acervo pessoal do Guilherme (confirmar licença) |
| **Inter** ExtraBold / Light / SemiBold | chips, nomes (primeiro nome forte, sobrenome fino), local e rodapé | Google Fonts (OFL) |
| **Instrument Serif itálico** | fonte de acento da campanha (usada no vídeo e em versões anteriores) | Google Fonts (OFL) |

## 6. Fotos usadas
| Imagem | Arquivo | Tratamento |
|---|---|---|
| Morros do sítio (topo) | `assets/camp/01_sitio_panoramicas/recorte_vertical_D1.jpg` (aéreo, Tito Filmes; **sem crédito na arte**, a pedido) | azul-noite, desce em degradê |
| Mãos levantadas (base) | `assets/camp/03_fotos_retiros_anteriores/y234.jpg` (foto do Guilherme) | contraluz quente: escuro → laranja-claro, parede escondida |
| Louvor dentro dos números | `assets/camp/03_fotos_retiros_anteriores/y43.jpg` (foto do Guilherme) | duotom creme/laranja com retícula, recortado dentro do "4" e do "6" |
| Pb. Mardem Santana | `assets/camp/04_preletores/novas/pb_mardem_santana_recorte.png` | recorte, contraste, luz quente de baixo |
| Pr. José Fernandes | `.../pr_jose_fernandes_recorte.png` | idem |
| Marcos Vinícius | `.../marcos_vinicius_recorte.png` | idem |
| Carla | `.../carla_recorte_final.png` (de `carla.jpg`, espelhada para olhar o grupo, braço do balanço removido) | idem |

Todas as fotos são de grupo ou de ministrantes no microfone e não há piscina nem roupa de banho, conforme as regras do cliente.

## 6b. Tratamento de cor das pessoas (função `grade_person` no script)
As quatro fotos vieram de lugares e luzes diferentes: estúdio branco (José), salão com terno azul saturado (Mardem), evento (Marcos) e luz amarela com rosa (Carla). Para todas viverem na mesma cena, cada uma passa pelos mesmos passos:
1. **Balanço de branco:** neutraliza a dominante de cor da foto original, a partir dos tons médios.
2. **Exposição:** normaliza o brilho médio para o mesmo valor nos quatro.
3. **Pontos de preto e branco comuns e curva S leve.**
4. **Cores fora da paleta perdem saturação:** o azul elétrico do terno vira azul-marinho e o rosa da roupa fica discreto.
4b. **Pele natural:** a saturação da pele de cada pessoa vai para o mesmo valor, sem exagero, e o excesso de amarelo sai. Antes desse passo, a pele do Mardem ficava "amarelo Simpson".
5. **Split-tone da cena:** sombras azul-noite e altas luzes âmbar, a mesma luz do fundo.
6. **Luz quente de baixo** (do culto) e **contorno laranja** vindo de trás.

7. **Profundidade:** a fileira de trás (José, Marcos e Carla) fica um pouco mais escura, com névoa azul-noite. O Mardem, na frente, fica mais nítido.
8. **Light wrap:** a luz do fundo vaza sobre a borda de cada pessoa.
9. **Mesmo grão** do fundo aplicado nas pessoas.
10. **Névoa quente na base dos corpos:** as pessoas "saem" da multidão. Essa névoa está dentro de `2_pessoas.png`.

Comparação antes/depois em `camp/ENTREGA/antes-depois-tratamento-de-cor.jpg`.

## 7. Conceito ("a noite no sítio")
- **Em cima:** o lugar, os morros do Sítio Retiro das Pedras à noite.
- **Embaixo:** a reunião, as mãos levantadas do louvor em contraluz.
- **No meio:** quem ministra, cada um com a sua função num chip ("PALESTRA", "PREGAÇÃO", "DINÂMICAS").
- **Luz:** uma só, quente e vindo de baixo, como o culto da noite. É ela que une tudo ao laranja da campanha.

**Lettering da data:**
- cada número tem inclinação e altura próprias;
- a foto do louvor fica dentro do "4" e do "6", e o "5" é laranja de destaque;
- um contorno creme deslocado acompanha os números;
- "DEZEMBRO" em pincel cruza a base, com um risco laranja embaixo;
- a barra de 3 dias indica sexta, sábado e domingo.

## 8. Como gerar de novo (se mudar algo)
```bash
python3 camp/compor_camp_v6.py story camp/saida_v6/story
python3 camp/compor_camp_v6.py feed  camp/saida_v6/feed
python3 camp/compor_camp_v6.py whats camp/saida_v6/whats
```
- **Dependências:** Python 3, numpy, Pillow.
- **Fontes:** em `~/.local/share/fonts`. Ver `docs/PROCESSO-TECNICO.md`.
- **Mudar nome ou foto de ministrante:** lista `PEOPLE`, no topo do script.

## 9. Dados do evento (conferidos)
- **EXPANSÃO CAMP · Retiro Jovem 2026.**
- **Data:** 4, 5 e 6 de dezembro (sexta a domingo).
- **Local:** Sítio Retiro das Pedras · Ravena · Sabará/MG.
- **Ministrantes:**
  - Palestra: Pr. José Fernandes;
  - Pregação: Pb. Mardem Santana (confirmar se é "Mardem" ou "Marden");
  - Dinâmicas: Marcos Vinícius e Carla.
- **Fora da arte:** sem valores e sem inscrições (faltando 1 semana, a pedido do Guilherme).
