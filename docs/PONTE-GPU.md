# PC do Guilherme como GPU remota (Ponte GPU)

O PC dele (i7-2600, **RTX 2060 6 GB**, Windows 11, atrás de CGNAT) busca tarefas numa ponte na internet.
A IA na nuvem manda pedidos HTTPS para a ponte; ele recebe avisos no Telegram (início, pronto, erro, ligando, desligando).

- **URL:** `https://ponte-gpu-production.up.railway.app` (variável `PONTE_URL`)
- **Chave:** variável de ambiente `PONTE_CHAVE`. **A chave NUNCA vai para o repositório.**
  Em toda requisição: cabeçalho `x-chave: <chave>`. Se a sessão não tiver a variável, peça a chave ao Guilherme
  (ou use o arquivo que ele enviou na conversa) só em memória/variável do shell.
- Cliente pronto: `ponte.py` (só biblioteca padrão).

```bash
python3 ponte.py status            # PC ligado? fila?
python3 ponte.py arquivos          # o que está na ponte (inclui o que ele mandou pelo celular)
python3 ponte.py tarefa video '{"fps":30}' drone.mp4 --descricao "..."
python3 ponte.py script blender cena.py logo.png --args 1080 1350 --timeout 120
python3 ponte.py esperar <id> ; python3 ponte.py baixar <id> resultados/
python3 ponte.py ligar ; python3 ponte.py tarefa desligar '{"teste":true}'
```

## Ponte 2.0 (30/11/2026) — o que mudou
- **Cancelar para de verdade**: `python3 ponte.py cancelar <id>` (ou `DELETE /tarefas/:id`) mata o processo no PC em ~15 s,
  até no meio de um render. (Na 1.x o cancelamento não fechava o Blender: o PC ficava ocupado até ele terminar.)
- **Repetir**: `ponte.py repetir <id>` copia a tarefa para o fim da fila (os arquivos de entrada precisam ainda existir).
- **Fila**: `ponte.py fila limpar | pausar | retomar`.
- **Log ao vivo**: `ponte.py log <id>`; o log sobe a cada ~20 s. Script que imprime `PROGRESSO: 42` (com `flush=True`)
  faz a barra andar — `camp/hoje/pc_blender.py` já manda um PROGRESSO por quadro salvo.
- **Erro completo** (até 1500 caracteres, traceback inteiro) no campo `erro`.
- `GET /pc` mostra `executando`, `pausada`, `naFila` e `alguemEntrou` (pessoa logada no Windows: o PC **não** desliga sozinho;
  "desligar" só com 30 min sem ninguém mexer).
- Queda de luz no meio: a tarefa volta para a fila 1 vez. Executor reiniciado: vira erro (usar `repetir`).
- Manual sempre atual: `ponte.py ajuda` (`GET /ajuda`); novidades: `ponte.py novidades` (`novidades ok` marca como lidas).

## Lições de render no PC (É HOJE, 30/11)
- Cycles: **sempre `scn.cycles.denoiser = "OPTIX"`**. O padrão (OIDN) cai no i7-2600 e leva ~70 s por quadro; com OptiX, ~2–4 s.
- Emissão que não precisa iluminar a cena: `material.cycles.emission_sampling = "NONE"`.
- O Python da ponte **não tem torch**: recorte de pessoas (RVM) e profundidade (Depth Anything) rodam na nuvem em ONNX
  (`camp/hoje/recorte_rvm.py`, `camp/hoje/profundidade.py`).
- Render longo: `scn.render.use_overwrite = False` deixa retomar pulando quadros prontos.

## Quando usar o PC
- **Aqui na nuvem:** texto, layout, flyer em prévia, poucas fotos, CPU de poucos minutos.
- **No PC:** vídeo (NVENC), interpolação de FPS (RIFE), upscale com IA (Real-ESRGAN), Blender/Cycles,
  rotoscopia (RobustVideoMatting), lotes grandes de fotos, qualquer coisa que leve > ~10 min aqui.
- Custo: ~US$ 0,05/GB que **sai** da ponte; arquivos somem em 3 dias. Não baixar/subir à toa.
- Criar tarefa já liga o PC (o tablet manda Wake-on-LAN a cada ~2 min; PC pronto em 2–4 min). Avise o Guilherme.

## Ligar / desligar
- `POST /ligar` ou criar tarefa. `GET /pc` → `ligado`, `vistoHa`, `naFila`, `rodando`.
- Desligar: tarefa `{"tipo":"desligar"}` — só desliga se ninguém estiver usando; se voltar erro, **não insistir em loop**.
- Se foi a ponte que ligou, desliga sozinho (10 min sem tarefas e 15 min sem uso).

## API
| Rota | Para quê |
|---|---|
| `PUT /arquivos/<nome>?offset=N` | envio em partes de até 8 MB (409 devolve `tamanhoAtual`) |
| `GET /arquivos` · `GET/DELETE /arquivos/<nome>` | listar · baixar (aceita Range) · apagar |
| `POST /tarefas` | `{"tipo","params","arquivos":[nomes],"descricao"}` → `{"id","pcLigado"}` |
| `GET /tarefas/<id>` · `GET /tarefas` · `DELETE /tarefas/<id>` | estado/progresso/log/resultados · últimas 50 · cancelar |

## Tipos de tarefa
| tipo | params |
|---|---|
| `video` | `brilho` −0,5..0,5 · `contraste` 0,5..2 · `saturacao` 0..3 · `nitidez` 0..2 · `fps` · `escala` 1..4 · `qualidade` CQ 14..32 |
| `fotos` | lote: brilho/contraste/saturacao/nitidez/autoajuste/largura_max/logo/logo_posicao/logo_escala/evento |
| `upscale_fotos` | `escala` 2..4 |
| `colagem` | utilitário simples (não é design final) |
| `script` | `linguagem` python/blender · `codigo` · `args` · `timeout_min` (≤360) · `blend` |
| `ligar` / `desligar` | — / `teste` |

`script` só roda se ele liberou `"permitirScripts": true` em `D:\PainelTablet\data\ponte.json`.
Entradas em `$PONTE_ENTRADA`, saídas em `$PONTE_SAIDA`. Ferramentas no PC: `FFMPEG` (nvenc), `BLENDER` 4.2
(Cycles OptiX/CUDA), `REALESRGAN`, `RIFE` + `RIFE_MODELOS`, `RVM_DIR`, `MARCAS` (logos e fontes dos eventos).
Roda em prioridade baixa, conta limitada: não instalar nada; **prévia curta antes do render completo**.

Contexto de edição no PC: `C:\Users\Administrador\Desktop\Edição\` (`CLAUDE.md`, `HANDOFF.md`,
`FLYERS\GUIA_DESIGN_FLYERS.md`) e `D:\Edicao_tools\`.

**Design de verdade (flyers, carrosséis) é feito aqui** no repositório; o PC é para o render pesado.
