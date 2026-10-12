---
name: flyer-eventos
description: Cria flyers, cartazes, convites e posts de divulgação de eventos (festa, show, workshop, palestra, feira, lançamento, promoção) com design profissional, em HTML renderizado para PNG/PDF, nos formatos de redes sociais (Feed 1080x1350, Story 1080x1920, quadrado 1080x1080) e de gráfica (A4, A5, A3, panfleto 10x15 cm) com sangria. Use quando o usuário pedir flyer, panfleto, cartaz, banner, convite, arte para Instagram/WhatsApp ou material de divulgação de um evento. Também em inglês (flyer, poster, event invite, social post).
---

# Flyer de evento

Objetivo: uma peça que se entende em 3 segundos, é bonita e sai pronta para postar ou imprimir.
Trabalhe como designer: decida, não ofereça dez opções. Entregue 1 proposta principal e, se
o usuário pedir, variações de cor ou de formato.

## 1. Antes de desenhar: levante o briefing

Pergunte só o que falta, numa única mensagem curta. Se o usuário já deu a informação, não repita a pergunta.

Obrigatório (sem isso o flyer não serve):
- **Nome do evento**
- **Data e horário** (com dia da semana)
- **Local** (nome e cidade; endereço completo se for impresso)
- **Como participar**: ingresso/preço, inscrição, "entrada gratuita", WhatsApp, link ou QR Code

Opcional, mas melhora muito: atrações/palestrantes, patrocinadores e logos, classificação etária,
tom do evento (formal, festa, família, tecnológico), cores da marca, foto ou logo já existentes,
destino (Instagram, WhatsApp, impressão).

**Nunca invente** data, preço, endereço, nome de atração, telefone ou link. Se faltar, use um
marcador visível (`[DATA]`) e avise na resposta. Informação errada num flyer impresso custa dinheiro.

## 2. Hierarquia: o que o olho lê, nessa ordem

1. **O quê**: nome do evento (maior elemento do texto).
2. **Quando**: data (segundo maior, em destaque de cor ou peso).
3. **Onde**: local.
4. **Como**: ingresso, link, QR Code, contato.
5. Resto: atrações, patrocinadores, letras miúdas.

Regras de conteúdo:
- No máximo **uma frase de apoio** (gancho). Flyer não é texto corrido.
- No máximo **3 níveis de tamanho** de texto além do título.
- Data em formato legível: `SÁB · 14 NOV · 20H`, não `14/11/2026 às 20:00:00`.
- Um único **chamado para ação** (ingressos, inscreva-se, aponte a câmera).
- Contraste mínimo 4,5:1 para texto; título bem acima disso.

## 3. Direção visual

Escolha uma direção coerente com o evento e use-a em tudo. Uma cor dominante (60-70%), uma de apoio e uma de destaque.

| Tipo de evento | Paleta sugerida | Tipografia | Clima |
|---|---|---|---|
| Show, balada, festival | fundo escuro, neon ou laranja/magenta | display condensada em caixa alta | energia, contraste forte |
| Corporativo, palestra, congresso | azul-marinho + branco + 1 destaque | sans geométrica limpa | confiança, ordem |
| Workshop, curso, tecnologia | grafite + ciano/verde-limão | sans moderna + mono para dados | técnico, atual |
| Feira, bazar, comunitário | cores quentes, fundo claro | sans amigável, títulos arredondados | acolhedor |
| Gastronomia, vinho, gala | creme/preto + dourado ou bordô | serifada de contraste + sans | sofisticado |
| Infantil, família | cores primárias suaves, formas orgânicas | arredondada, peso alto | alegre, legível |
| Religioso, cultural | paleta sóbria da instituição | serifada clássica | respeito, tradição |

Se o cliente tem marca: use as cores e a fonte dele e deixe o logo respirar (espaço livre ao redor
igual à altura do logo).

Tipografia:
- **No máximo 2 famílias** (uma de título, uma de texto). Use Google Fonts via CSS (`Inter`, `Poppins`,
  `Montserrat`, `Bebas Neue`, `Anton`, `Playfair Display`, `Space Grotesk`, `DM Serif Display`).
- Título: peso 700-900, entrelinha 0,9-1,05, espaçamento levemente negativo.
- Texto pequeno: peso 500+, nunca abaixo de ~28 px em peça de 1080 px de largura.
- Texto sobre imagem: use camada escura/gradiente por baixo, nunca confie só no contraste da foto.

Composição:
- Grade simples (margem externa de 6-8% da largura), alinhamento à esquerda ou centrado, não os dois.
- Um **elemento de impacto**: foto recortada, forma geométrica grande, tipografia gigante, ilustração.
- Espaço vazio é design. Se está apertado, corte texto antes de diminuir fonte.
- Evite: mais de 3 cores fortes, sombra pesada em tudo, texto curvado desnecessário, clip-art,
  efeito "WordArt", fundo com padrão atrás de texto.

Imagens:
- Só use fotos/logos que o usuário forneceu ou que sejam livres de direitos. **Não use** foto
  de pessoa real, marca ou artista que o usuário não enviou.
- Sem foto: gere o impacto com formas, gradientes, ruído sutil, tipografia grande ou SVG próprio.
- Logos de patrocinadores: alinhados, mesma altura visual, monocromáticos se houver conflito de cores.

## 4. Formatos

| Destino | Tamanho (px) | Observação |
|---|---|---|
| Feed Instagram | 1080 x 1350 (4:5) | formato que ocupa mais tela; padrão |
| Quadrado | 1080 x 1080 | WhatsApp, Facebook, LinkedIn |
| Story / Reels / Status | 1080 x 1920 | deixe ~250 px livres em cima e embaixo (interface do app) |
| A4 retrato | 2480 x 3508 (300 dpi) ou 210x297 mm | impressão |
| A5 | 1748 x 2480 | panfleto grande |
| Panfleto 10x15 cm | 1181 x 1772 | |
| A3 cartaz | 3508 x 4961 | |

Impressão: peça com **sangria de 3 mm** por lado (arte um pouco maior que o corte), mantenha textos
e logos a pelo menos **5 mm da borda de corte**, resolução de 300 dpi. Se a gráfica pedir **CMYK**,
avise que o PDF gerado aqui é RGB e que a conversão é feita pela gráfica ou no Acrobat/Photoshop;
não prometa fidelidade de cor.

Se o usuário não disse o destino, faça **Feed 1080x1350** e ofereça Story e A4 em seguida.

## 6. Como produzir (HTML -> PNG/PDF)

Construa o flyer em **um único HTML autocontido**, com CSS em variáveis, e renderize com Playwright
(Chromium). Isso dá texto nítido, fontes boas e fácil ajuste.

Estrutura:

```html
<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@500;700&display=swap" rel="stylesheet">
<style>
  :root{ --bg:#0b1630; --fg:#ffffff; --accent:#ff7a1a; --soft:#9db2d9; --w:1080px; --h:1350px; --m:72px; }
  *{ box-sizing:border-box; margin:0 }
  html,body{ width:var(--w); height:var(--h); background:var(--bg); color:var(--fg);
             font-family:'Inter',sans-serif; -webkit-font-smoothing:antialiased }
  .flyer{ position:relative; width:var(--w); height:var(--h); padding:var(--m); overflow:hidden;
          display:grid; grid-template-rows:auto 1fr auto; }
  h1{ font-family:'Anton',sans-serif; font-size:190px; line-height:.92; text-transform:uppercase }
  .date{ font-size:54px; font-weight:700; color:var(--accent) }
  /* ...formas, foto, rodapé... */
</style>
</head>
<body><main class="flyer">…</main></body></html>
```

Render (PNG e PDF):

```js
// render.js  ->  node render.js flyer.html feed
const { chromium } = require('playwright');
(async () => {
  const [file, name = 'flyer'] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
  await p.goto('file://' + require('path').resolve(file));
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: `${name}.png` });                          // 2160x2700 reais
  await p.pdf({ path: `${name}.pdf`, width: '1080px', height: '1350px', printBackground: true });
  await b.close();
})();
```

Notas práticas:
- Se o ambiente não tem internet para as fontes, use fontes locais (WOFF2 via `@font-face`) ou as
  seguras do sistema; confira sempre o render, as fontes podem ter caído para a padrão.
- Para vários formatos, mude só `--w`, `--h` e o layout com `@media`/classes (`.is-story`, `.is-a4`);
  mantenha o conteúdo no mesmo HTML.
- Para impressão: `@page { size: 210mm 297mm; margin: 0 }`, arte de 216x303 mm (com sangria) e
  `printBackground: true`.
- **QR Code**: gere localmente (`qrcode` em Python/Node) como SVG e embuta; mínimo 2,5 x 2,5 cm
  impresso, com margem branca ao redor e contraste escuro sobre claro. Teste a leitura de verdade
  decodificando a imagem gerada.
- Ícones: SVG inline simples (calendário, pin de local, relógio) com traço uniforme.

## 5. Texto: tom e redação

- Verbos curtos e diretos: "Garanta seu ingresso", "Inscreva-se grátis", "Aponte a câmera".
- Português correto, com acentos e sem erros: **releia todo o texto no fim** (nomes, datas, telefones).
- Número de telefone/WhatsApp formatado `(31) 99999-9999`; link curto e legível.
- Se for evento gratuito, diga **GRATUITO** com destaque; se tiver vagas limitadas, diga o número real,
  nunca invente escassez.
- Inclusivo e sem promessas que o usuário não confirmou (open bar, brindes, atração "confirmada").

## 7. Processo e verificação (obrigatório)

1. Briefing mínimo -> escolher direção visual (uma frase dizendo qual e por quê).
2. Montar o HTML e **renderizar**.
3. **Olhar a imagem gerada** (não só o código) e checar:
   - Dá para ler nome, data, local e como participar em 3 segundos, de longe e reduzido a 300 px?
   - Nada cortado, nada colado na borda, textos sem quebra feia (viúvas, "palavra órfã" no fim da linha).
   - Contraste bom nos textos pequenos; logos nítidos; alinhamentos consistentes.
   - Todos os dados batem com o briefing (data, hora, local, link, telefone).
   - Story: nada importante nas faixas de 250 px do topo e da base.
4. Corrigir e renderizar de novo. Só então entregar.

Entrega: arquivo(s) final(is) (PNG para redes, PDF para gráfica) + o HTML-fonte (para editar depois),
com nomes claros (`evento-feed-1080x1350.png`). Na resposta, diga em poucas linhas:
a direção visual escolhida, o que ficou como `[marcador]` por falta de informação, e o que você
não conseguiu verificar (ex.: cor em CMYK, leitura do QR numa impressão real).

## 8. Variações e ajustes

Quando o usuário pedir mudança, mude **só o pedido** e preserve o resto. Variações úteis, em ordem
de pedido mais comum: outra paleta, outro formato (Story/A4), versão sem foto, versão
minimalista, versão com mais destaque no preço. Para uma série (várias datas, vários palestrantes),
gere os flyers a partir de **um único template com dados em JSON**, para manter tudo consistente.

## 9. Limites

- Não imite a identidade visual de marcas, artistas ou organizações que o usuário não representa.
- Não coloque dados pessoais (telefone de terceiros, endereço residencial) sem o usuário confirmar
  que podem ser públicos.
- Não prometa resultado de impressão: papel, tinta e gráfica mudam a cor; recomende pedir **prova**
  antes de imprimir tiragem grande.
