# Flyer de saída do Expansão Camp (pedido no grupo, 1/12)
Pedido (Mizael/Ezequiel): "informações sobre saída e o horário… vai sair da VL-6, 1000, horário 16h; foto de ônibus; algo profissional".

- Conceito: **passagem de embarque** — origem (R. VL-6, 1000 · Nova Contagem, Contagem - MG) → destino (Sítio Retiro das
  Pedras · Ravena, Sabará/MG); canhoto com **EMBARQUE 16H** (dado principal, maior elemento) e data.
- Cena: céu de fim de tarde (saída às 16h), serra ao fundo, ônibus em contraluz com farol aceso.
- Ônibus: foto livre do Wikimedia Commons ("Ônibus da Itapemirim em Timóteo MG"), **nome, número, placa e pintura da
  empresa apagados** (não dar a entender qual empresa faz a viagem). Recorte: rembg isnet-general-use.
- **Data "SEX · 4 DEZ" foi deduzida** (1º dia do Camp, sexta-feira): confirmar com o Guilherme.
- `compor_saida.py` → `ENTREGA/saida-camp_story_1080x1920.png` e `ENTREGA/saida-camp_whatsapp_1080x1080.png`.

## v2 (Guilherme mostrou caravanas antigas: "não o design, o modo de comunicação")
- Título **"CARAVANA"** (palavra que o pessoal reconhece) + "rumo ao Expansão Camp".
- "SAÍDA: **Sede Setorial de Nova Contagem**" (nome conhecido) + endereço com bairro; "HORÁRIO 16H"; data no formato
  deles: "SEXTA · 04/12".
- Do design, só o do Conex serve de referência: ônibus **monocromático na cor da marca** → aqui em duotone azul-marinho/laranja.
- Retorno: as caravanas antigas informavam ("Retorno após o evento"); **não temos o dado** → perguntar.

## v3 — `compor_caravana.py` (Guilherme: "faltou criatividade, parece Canva fraco, letras ilegíveis; olhe o Conex Nacional")
Referência de nível: **"Caravana Conex Nacional '23"** (endesign). Linguagem de rua: spray laranja com escorrido,
título "CARAVANA" de borda a borda com desgaste, fita "RUMO AO EXPANSÃO CAMP", papel rasgado com "EXPANSÃO CAMP" repetido,
setas oficiais do Expansão (azul-claro da faixa do logo) apontando para a frente, informações em **fitas** de alto
contraste (Anton + Montserrat Black), ônibus grande **pintado de laranja** cortado pela borda (marcas da empresa apagadas
por inpainting). Saída: `ENTREGA/caravana-camp_story_1080x1920.png`, `ENTREGA/caravana-camp_whatsapp_1080x1080.png`.
A versão "passagem" (`compor_saida.py`) foi reprovada.
- v3.1 (Guilherme: "é disso que estou falando desde o primeiro flyer… só faltou um lettering"): `lettering()` desenha
  CARAVANA letra a letra — diminui para a direita (a caravana indo embora), inclinada para frente, letras encaixadas com
  vão fino, riscos de velocidade cortando C-A-R, sombra sólida em bloco ferrugem (volume, sem contorno grosso), desgaste.
  Logo virou adesivo com borda branca (combina com as fitas).
- v3.2 (Guilherme: "efeitos no flyer, luz etc., sem exagero, algo profissional"): `onibus_em_movimento()` — borrão de
  movimento só na traseira, poeira da estrada nas rodas (névoa 104, tingida), farol aceso + flare anamórfico (pack 08);
  `acabamento()` — vazamento de luz quente SÓ no canto de cima (049, máscara radial), brilho suave nas partes claras,
  cor unificada (luz quente, sombra fria) e vinheta. Lição: light leak na tela inteira deixou tudo leitoso; usar máscara.
- v3.3 ("botar a luz no farol"): o farol acende no FORMATO da peça (contorno medido na foto original, 330–411 px):
  lente branco-quente + brilho + halo laranja + facho para a frente + flare anamórfico (pack 08), tudo em modo Tela.
- v3.4 ("o ônibus todo sujo é estranho"): textura de desgaste aplicada ANTES do ônibus (só fundo e grafismo); ônibus
  limpo, com nitidez e contraste local; poeira reduzida (0,18). Regra: desgaste é para papel/spray/letra, não para o produto.
- v3.5 ("o brilho está no para-choque, não no farol"): só o farol visível acende (o outro fica no canto do para-choque);
  o ponto mais quente da textura de flare é localizado e alinhado ao centro do farol (a textura 08 não é centrada).
- v3.6 ("a luz laranja vazando não faz sentido"): farol de LED = luz BRANCA levemente fria (halo, facho, núcleo e o flare
  convertido para branco-frio); vazamento de luz laranja do canto REMOVIDO (luz sem fonte). Regra: toda luz precisa de
  fonte visível e da cor dessa fonte.

- 01/12 12:22: Mizael confirmou com o motorista: **saída às 17:00** (não 16h). Arte atualizada.
