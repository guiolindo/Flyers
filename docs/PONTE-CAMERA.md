# Ponte Câmera — fotos da Nikon do Guilherme durante o Expansão Camp (4–6/12)

- Câmera: **Nikon P510**, ligada ao celular do Guilherme; ele manda no chat um link `.../cam/s/<sessão>` + senha.
- **Link e senha são temporários** (valem só enquanto a câmera está ligada no celular) e **nunca vão para o repositório**.
- Fluxo: GET no "acesso direto" que ele mandar → seguir o campo `ajuda` da resposta:
  1. listar arquivos; 2. baixar **miniaturas** para escolher; 3. baixar **originais só das escolhidas**;
  4. `para-ponte` quando precisar mandar algo para a GPU do PC (ver `docs/PONTE-GPU.md`).
- Se responder `{"erro":"sessão não existe (a câmera foi desconectada?)"}`: câmera desligada → avisar e esperar novo link.

## Escolha (curadoria) — regras do evento valem para TODA foto
Ver `docs/EVENTO-EXPANSAO-CAMP-2026.md`: nada de roupa de banho (piscina só vazia); foto de **uma pessoa só** apenas no
microfone ou tocando instrumento; grupo pode tudo; nunca recortar pessoas como estilo; não inventar nomes.
Descartar: tremida, olho fechado, boca torta no meio da fala, gente cortada no meio da cabeça, contraluz sem rosto.

## Tratamento: `camp/fotos/tratar.py`
Cor natural de fotógrafo de evento (sem teal/laranja, sem halação, sem vinheta pesada — "cara de IA"):
balanço de branco parcial que **nunca esfria**, níveis + meios-tons no lugar (abre foto escura/contraluz), sombra aberta,
contraste local só nos meios-tons (sem halo), vibração protegendo pele, nitidez de saída.
Saídas: `_tratada.jpg` (cheia), `_feed.jpg` (4:5 1080×1350; use `--recorte` se o corte central cortar alguém),
`_story.jpg` (9:16 com a foto INTEIRA sobre fundo desfocado dela mesma). `--folha PASTA saida.jpg` = folha de contato.
Testado em fotos de 2024 (a24 preletor, a29 culto, a04 contraluz): rosto mais aberto, cor fiel.

## Entregas do fim de semana
Carrossel do Instagram (4:5, até 10 fotos, capa forte), stories, e o que o Guilherme pedir. Sempre PNG/JPG pronto,
mandado pelo chat; tudo commitado no branch.
