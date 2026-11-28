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
