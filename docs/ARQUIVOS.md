# Mapa do repositório

## Raiz
| Arquivo | O que é |
|---|---|
| `CLAUDE.md` | ponto de entrada: regras e onde ler cada coisa |
| `render.js` | renderiza HTML → PNG (2×) e, com `PDF=1`, PDF (Playwright) |
| `recortar.py` | remove o fundo de uma foto de pessoa (rembg/birefnet) |
| `tratar_foto.py` | trata cor e borda do recorte |
| `packs_miniaturas.py` | gera folhas de miniaturas dos packs |
| `ponte.py` | cliente da Ponte GPU (PC do Guilherme); precisa de `PONTE_CHAVE` no ambiente |
| `render_tela.js` · `compor_tema_14nov.py` | tela de projetor 1920×1080 (render + acabamento) |
| `compor_vitor*.py` | composições em camadas do flyer do Vitor (v1→v5; **v5 é o modelo atual**) |
| `flyer.html` | flyer final "Do processo ao propósito" (17/10) |
| `tema.html` | tema 1920×1080 fundo preto do 17/10 |
| `culto-14nov*.html` | versões HTML do flyer de 14/11 |
| `*.png` na raiz | saídas renderizadas (nome = evento + versão) |

## Pastas
| Pasta | O que é |
|---|---|
| `docs/` | diretrizes, cliente, processo, histórico, este mapa |
| `referencias/` | artes de referência + `LEIA-ME.md` com a análise |
| `referencias/guilherme/` | flyers antigos do Guilherme (2021–2025) + análise; estilo dele, não nível |
| `assets/` | fotos de preletores, recortes, logos prontos, fundos usados |
| `assets/marca/` | logos e identidade do cliente (Drive) + `LEIA-ME.md` |
| `assets/packs/` | packs de luz, fumaça, texturas, fontes e acervo pessoal + `LEIA-ME.md` |
| `.claude/skills/flyer-eventos/` | skill genérico de flyers |

## Convenção de nomes (daqui pra frente)
`<evento>-<ddmmm>-<formato>-<versao>.png`, ex.: `culto-expansao-14nov-feed-v5.png`;
script de composição `compor_<evento>_<data>.py`.
- `fotos-15anos/` — edição da festa de 15 anos: `grupos.txt` (cenas), `nitidez.py` (foco), `editar.py` (edição), `lista-final.txt` (escolhidas e ajustes). Sem fotos no git.
