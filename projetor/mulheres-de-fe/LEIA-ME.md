# Banner de projetor animado — Mulheres de Fé de Nova Contagem 2026

Evento: 28/11/2026 18h · tema **Valores Inegociáveis** (Efésios 4:29) · preletora **Raquel Elioenai** · Pastor local José Marcos.
Identidade do flyer do evento: azul-marinho, dourado, creme, flores. No projetor: **fundo preto, só cores claras**.

| Arquivo | O que é |
|---|---|
| `preparar_camadas.py` | gera as camadas PNG (fontes ficam aqui) + `layout.json` |
| `animar.py` | anima e codifica (NVENC no PC via `FFMPEG`; libx264 local). Modos `intro`, `loop`, `quadro:<s>` |
| `tarefa_pc.py` | wrapper da tarefa `script` da Ponte GPU (descompacta `mulheres_camadas.zip` e roda) |

Saídas: `mulheres-de-fe_intro_1920x1080.mp4` (5 s, revelação, tocar uma vez) e
`mulheres-de-fe_loop_1920x1080.mp4` (60 s, sem emenda, deixar em repetição).
Loop: partículas douradas, brilho respirando, luz no título aos 15 s e 45 s, onda nas letras aos 30 s,
luz em "Valores" aos 52 s. Referência de linguagem: vídeo After Effects antigo do Guilherme (revelação com luz/desfoque).
