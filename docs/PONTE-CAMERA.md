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

## Edição em dois níveis (04/12)

- `camp/fotos/tratar.py` (v2) é o **tratamento natural** para todas as fotos: ruído (NL-means), fusão de exposição de uma
  foto só (Mertens), dodge & burn nas pessoas, rosto no alvo sem embranquecer, clareza com filtro guiado fora da pele,
  vibração com pele protegida (máscara de pele SUAVE: limiar binário fazia manchas laranja no braço).
- `camp/fotos/arte.py` é o **nível "antes e depois de fotógrafo"** (pedido do Guilherme com 5 exemplos: névoa laranja,
  sol com brilho, céu dramático, fundo turquesa, céu de pôr do sol). Só para as melhores fotos.
  `python3 camp/fotos/arte.py foto.jpg --receita palco|sol|cor --saida pasta [--luz x,y] [--sem-sol]` (v3)
  - REGRA DO GUILHERME (04/12): a edição tem que fazer sentido na cena. Nada de pessoa "descolada" nem "um monte
    de camada empilhada": UMA luz para a cena toda (pessoa inclusive), mesmo ar/névoa e mesma cor por cima de tudo,
    light wrap na borda, grão igual no fim. Escolher a receita OLHANDO a foto; só adicionar o que o contexto permite
    (sol só se há céu/luz de fora; sem fonte de luz → só cor).
  - palco: foco de refletor caindo no rosto de quem canta/prega, resto da cena cai para a sombra.
  - sol: luz de fora (céu/pátio claro) com névoa quente e contraluz; `--sem-sol` quando o céu não aparece.
  - cor: sem fonte de luz plausível → profundidade + gradação (fundo frio, pele quente).
  - Não usar níveis que estiquem os brancos no fim: desfaz a queda de luz.
- Erros já corrigidos (não voltar): halo claro em volta da pessoa (o desfoque misturava a cor da pessoa no fundo →
  desfoque só do fundo; o burn agora entra um pouco na borda e pega a franja branca do cabelo); "estrela" de raios de
  clipart; bokeh de bolinhas (parecia falso, desligado); contorno de rim light; sombras azuis demais em roupa preta.
- Modelos (não estão no repo, baixar na sessão): rembg `u2net_human_seg`; YuNet em `~/.cache/modelos/yunet.onnx`
  (baixar de media.githubusercontent.com — o link github.com/raw entrega só o ponteiro LFS).
- Fontes das técnicas: fstoppers (fluxo de edição de eventos, tom de pele natural), adorama (dodge & burn),
  Adobe (denoise de ISO alto, enhance details), PMC3934388 (fusão de exposição com filtro guiado),
  Hessel WACV 2020 (extended exposure fusion).
