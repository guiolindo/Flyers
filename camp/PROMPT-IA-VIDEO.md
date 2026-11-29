# Prompt para a IA de vídeo (copiar e colar)

---

Você vai fazer o **vídeo de divulgação do EXPANSÃO CAMP 2026**, que **termina no flyer dos preletores**. O flyer já está pronto, com as camadas separadas.

**Repositório:** `guiolindo/Flyers` (GitHub, privado)
**Branch:** `claude/new-session-ffqecm`
**Clonar:**
```
git clone -b claude/new-session-ffqecm https://github.com/guiolindo/Flyers.git
```

## Leia primeiro
1. `camp/COMPOSICAO-E-VIDEO.md`: composição completa, camadas, posições, roteiro de animação sugerido, paleta, fontes, fotos e tratamento de cor.
2. `docs/EVENTO-EXPANSAO-CAMP-2026.md`: regras obrigatórias do cliente (fotos permitidas e proibidas, sem valores, sem emoji, paleta e fontes da campanha).
3. `docs/PONTE-GPU.md`: se precisar de GPU, o PC do Guilherme (RTX 2060) pode renderizar pela Ponte GPU. A chave vem do usuário e **nunca** entra no repositório.

## Arquivos que você vai usar
| O quê | Onde |
|---|---|
| Flyer final story 1080×1920 (último quadro do vídeo vertical) | `camp/ENTREGA/instagram-story_1080x1920.png` |
| Flyer final feed 1080×1350 | `camp/ENTREGA/instagram-feed_1080x1350.png` |
| Flyer final WhatsApp 1080×1080 | `camp/ENTREGA/whatsapp_1080x1080.png` |
| **Camadas para animar** (PNG com transparência, no tamanho final, alinhadas em 0,0) | `camp/saida_v6/story/`, `camp/saida_v6/feed/` e `camp/saida_v6/whats/`: `1_fundo.png`, `2_pessoas.png`, `3_titulo.png`, `4_informacoes.png`, `5_logo.png` + `layout.json` |
| Logo oficial do Camp (laranja e original) e versão 3D do Blender | `assets/camp/02_logos/` |
| Fotos dos retiros anteriores, já filtradas pelas regras | `assets/camp/03_fotos_retiros_anteriores/` |
| Imagens do sítio (drone e celular) | `assets/camp/01_sitio_panoramicas/` |
| Fotos e recortes dos ministrantes | `assets/camp/04_preletores/novas/` |
| Fontes | Anton, Inter e Instrument Serif (Google Fonts); "DEZEMBRO" usa Storm Gust, do acervo do Guilherme |

## O que entregar
- Vídeo vertical **1080×1920** (Reels/Stories), terminando exatamente no `instagram-story_1080x1920.png`. Os últimos 2 a 3 s ficam parados no flyer.
- Se der, uma versão **1080×1350** que termine no flyer do feed.
- Siga o roteiro da seção 3 do `COMPOSICAO-E-VIDEO.md` para a parte final: fundo, pessoas, logo, "4·5·6", "DEZEMBRO", barra de dias, chips e nomes. Use as camadas na ordem 1→5.

## Dados do evento (não inventar nada além disso)
- **EXPANSÃO CAMP · Retiro Jovem 2026**, do Ministério Expansão (IPDA), Nova Contagem.
- **Data:** 4, 5 e 6 de dezembro de 2026 (sexta a domingo).
- **Local:** Sítio Retiro das Pedras · Ravena · Sabará/MG.
- **Ministrantes:**
  - Palestra: Pr. José Fernandes;
  - Pregação: Pb. Mardem Santana;
  - Dinâmicas: Marcos Vinícius e Carla.
- **Instagram:** @expansao_nova_contagem.
- **Não colocar:** valores, inscrições ou contatos (falta 1 semana), distância do sítio, emoji ou tema (ainda não definido).

## Regras do cliente (obrigatórias)
- **Igreja conservadora:** nada de roupa de banho, nem de longe ou do alto. **Piscina só vazia.**
- **Foto de uma pessoa só:** apenas no microfone ou tocando instrumento. Foto de grupo pode ser em qualquer momento.
- **Fotos proibidas:** não usar as fotos do rapaz do álbum de 2024 (202, 221, 222, 237, 238, 240). A pasta de fotos já foi filtrada.
- **Recortes:** não recortar pessoas das fotos do retiro como colagem. Só os ministrantes aparecem recortados.
- **Estilo:**
  - Evitar: glitch, flash em toda batida, letra esticada, contorno grosso, lens flare, neon, "PARE DE ROLAR".
  - Nível esperado: profissional, de After Effects. Movimentos suaves, com easing.
- **Paleta:** laranja `#E2632A`, ferrugem `#C8501E`, creme `#F6ECDC`, azul-marinho `#1D2A38`, quase-preto `#0B0D10`.
- **Crédito:** sem crédito da Tito Filmes no flyer, a pedido do Guilherme. Se o vídeo usar as imagens de drone da Tito, pergunte a ele se entra o crédito "Imagens: Tito Filmes".
- **Termos:** use "Preletor"/"Preletora" ou a função (Palestra, Pregação, Dinâmicas), nunca "Pregador".

## Antes de entregar
Confira o último quadro **pixel a pixel** contra o `instagram-story_1080x1920.png`, porque a transição tem que "pousar" no flyer sem pulo. Mande uma prévia curta para o Guilherme aprovar antes do render final.
