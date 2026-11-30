# "É HOJE" — vídeo do dia do evento (4/12/2026, 1º dia do Expansão Camp)

Pedido do Guilherme: "algo cabuloso pro dia do evento, outro patamar em edição, Blender, tudo que pensar…
faça pesquisas de nível cinematográfico".

## 1. Pesquisa: o que separa um teaser "de cinema" de um "de template"

| Técnica | O que é | Como entra aqui |
|---|---|---|
| **Texto 3D rastreado na filmagem** | câmera 3D resolvida a partir do vídeo, texto vive no chão do lugar real, com sombra (shadow catcher) | o PC já tem `track_plane.py` (erro 0,2 px) e o drone com a logo oficial pousando no gramado (`out_story_oficial`) |
| **Luz volumétrica / god rays** | névoa no volume + contraluz forte; os objetos recortam os raios | plano-herói CG: contraluz laranja atrás de "HOJE" atravessando névoa |
| **Revelação por luz** | o título não "aparece": a luz é que o revela | as letras começam como silhuetas e esquentam no drop |
| **Faíscas/partículas com motion blur** | partículas emissivas com obturador de 180° viram rastros | brasas subindo; explosão de faíscas no impacto |
| **Speed ramp** | acelera/desacelera dentro do plano para marcar a batida | cortes do refrão: entrada lenta, pancada rápida no tempo 1 |
| **Corte no tempo 1 / frase musical** | a estrutura do vídeo segue as frases de 8 compassos da música | ponte (calma) → subida → refrão final (drop) → paradas finais da banda na cartela |
| **Light leak / film burn em Screen** | só como transição, com parcimônia | só nas trocas de seção, nunca em toda batida |
| **Grade de filme** | sombras frias, altas quentes; halation (brilho vermelho-laranja nas altas); grão depois do LUT, 8–15% | mesma lógica do Camp: azul-marinho nas sombras, laranja nas luzes; pele mexida o mínimo |
| **Tremor de câmera no impacto** | decai em ~0,25 s | no drop, no 3D e no 2D |
| **Desenho de som** | sub/impacto no drop, riser na subida, silêncio de meio tempo antes do drop, ducking | igual ao "Faltam 4", com o silêncio antes do drop |

O que o Camp proíbe e continua valendo: glitch, flash em toda batida, letra esticada, contorno grosso,
"PARE DE ROLAR", colagem recortada, fotos de 1 pessoa fora do microfone/instrumento, roupa de banho,
fotos 202/221/222/237/238/240 de 2024, preço.

Fontes da pesquisa: tutoriais de texto 3D em filmagem (Adobe AE 3D Camera Tracker; Nik Kottmann/Blender;
Alden Peters/Skillshare), god rays no Cycles (J. S. Abbott/ArtStation 2025; Blender Guru; BlenderArtists),
energia em edição de evento (Nikon "Cut to the chase"; PremiumBeat; Videomaker "film burns"; PetaPixel 2026),
grade e halation (tutoriais DaVinci/After Effects; guias de grão 8–15%).

## 2. Música: "1000 Graus" (Renascer Praise), 4:31,98 → 5:28,5 (≈56 s)

152 BPM. Trecho escolhido pela forma, não por acaso:

| Música | Vídeo | Seção | O que acontece |
|---|---|---|---|
| 4:31,98 | 0,0 s | **ponte** (meio tempo, só voz/teclado) | abertura atmosférica |
| 4:44,52 | 12,5 s | **subida** (a bateria volta) | cortes acelerando, 3·2·1 |
| 4:57,09 | 25,1 s | **refrão final** (banda inteira) | DROP: "É HOJE" em 3D |
| 5:20,6–5:27,7 | 48,6–55,7 s | **paradas da banda** | cartela batendo nas paradas |

## 3. Roteiro

1. **0–12,5 s · "A espera."** Drone do sítio ao amanhecer (D1), névoa, barras de cinema que vão se abrindo.
   Letreiro pequeno em Instrument Serif itálico: *4 de dezembro.* Depois, louvor em câmera lenta.
2. **12,5–25 s · "Contagem."** Cortes de 4 → 2 → 1 tempo (louvor, gincana, lago, grupo). "3", "2", "1" em Anton,
   retomando a série de contagem. Riser. Último tempo: preto e meio silêncio.
3. **25 s · DROP · plano-herói CG (Blender).** "É" em serifado itálico encaixado sobre "HOJE" em Anton,
   metal escuro que **esquenta a 1000 graus** (laranja do Camp), contraluz atravessando névoa, faíscas.
   Câmera recua e sobe; tremor no impacto.
4. **~28 s · o lugar.** Drone rastreado com a logo 3D oficial pousando no gramado (já renderizado no PC).
5. **~31–48 s · refrão.** Montagem de 2 tempos com speed ramp: louvor, gincana, grupos, sítio.
   Trocas de seção com whip e light leak. Poucas palavras.
6. **48,6–56 s · cartela.** Logo 3D oficial + **É HOJE** + 4·5·6 DEZ + Sítio Retiro das Pedras · Ravena, Sabará/MG,
   cada linha numa parada da banda. Fade.

Crédito "Imagens: Tito Filmes" pequeno na cartela, porque o vídeo usa drone (regra do evento).

## 4. Onde cada parte é feita
- **PC (RTX 2060, via ponte):** plano-herói CG (`blender_hoje.py`, rodado por `pc_blender.py`),
  drone com a logo oficial (`out_story_oficial`, já pronto).
- **Nuvem:** montagem, grade, letreiros, som (`montar_hoje.py`, `audio_hoje.py`).

---

## 5. v2 — depois do feedback "isso dá pra fazer no KineMaster"

Feedback do Guilherme (30/11): o roteiro v1 (cortes + texto por cima + whip + light leak) é nível de app.
Pediu efeito "de verdade", com **design inteligente e direção**: pode ser grande como em filme, desde que tenha motivo,
e que **prenda desde o primeiro segundo**.

Conceito: **"1000 Graus"**, o dia em que o sítio pega fogo. Todo efeito sai dessa ideia.

| Momento | Efeito | Por que existe |
|---|---|---|
| 0–3,5 s · gancho | "É HOJE" 3D **rastreado no gramado real** do drone (`blender_hoje_drone.py`), acende em brasa no drop (0,4 s); placa levada ao fim de tarde para a brasa aparecer; luz na grama | o título está **no lugar** do evento, não colado na tela |
| 3,5–6,7 s | close do mesmo metal (CG, `blender_hoje.py`) | plano geral → close, como em cinema |
| 6,7 s | tilt para cima com as brasas → luzes do teto do louvor | movimento casado: o fogo vira o culto |
| 6,7–9,8 s | "PRA ADORAR." **atrás das pessoas** (recorte RVM) | quem adora está na frente da palavra |
| 13 s e 20,8 s | troca de seção por **queima** (linha fina em brasa) | mesmo fogo do título, não transição de pacote |
| 20,8–23,9 s | foto do grupo em **2,5D** (profundidade Depth Anything); "JUNTOS." atrás do grupo | a câmera entra na foto; o grupo fica na frente da palavra |
| 23,9 s → fim | cartela em zonas nas paradas da banda; "É HOJE" na última | um dado por vez, hierarquia limpa |

Música: refrão final de "1000 Graus", de 4:56,7 a 5:30 (~34 s), começando 0,4 s antes do drop.

### Lições técnicas (PC)
- **Denoiser OptiX sempre** (`scn.cycles.denoiser = "OPTIX"`): o OIDN cai no i7-2600 e leva ~70 s por quadro (com OptiX: ~4 s).
- Emissão das letras e das brasas com `emission_sampling = NONE` (a luz na grama vem das luzes pontuais).
- O Python da ponte **não tem torch**: recorte RVM e profundidade rodam aqui na nuvem em ONNX
  (`recorte_rvm.py`, `profundidade.py`).
- Cancelar tarefa na ponte **não fecha o Blender** que já está rodando; render agora é retomável (`use_overwrite=False`).
- O apoio do texto (U,V) fica sob o H/O; o centro visual é ~0,27 × largura à direita (`fogo_proj.py`).
- Marca d'água da Tito no drone fica em x > 1095 px: o recorte 9:16 nunca passa disso.
