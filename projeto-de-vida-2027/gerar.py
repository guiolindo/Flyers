"""Meu Projeto de Vida 2027 — A4 deitada com 2 cartões A5 (frente e verso), para imprimir e cortar ao meio.
Conceito: "projeto" = PLANTA de arquitetura. A vida é a casa construída sobre a rocha (Mateus 7:24);
as 4 áreas (saúde, família, finanças, vida com Deus) são os 4 pilares; o ano vai no frontão, como data de fachada.
Verso: a mesma planta em papel claro, com espaço para escrever em cada pilar.
uso: python3 projeto-de-vida-2027/gerar.py   → saida/*.html, *.pdf, *.png
"""
import os
import subprocess

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(D)
OUT = os.path.join(D, 'saida')
os.makedirs(OUT, exist_ok=True)
F = os.path.expanduser('~/.local/share/fonts/')
TEX_ESC = R + '/assets/packs/Texturas/Resource Boy - Black Paper Textures/'
TEX_CLA = R + '/assets/packs/Texturas/Resource Boy - White Paper Textures/'
tex_esc = TEX_ESC + sorted(os.listdir(TEX_ESC))[0]
tex_cla = TEX_CLA + sorted(os.listdir(TEX_CLA))[1]
LOGO = R + '/assets/logo-ipda-oficial.png'
FUNDO = D + '/foto/fundo.jpg'          # estrada ao nascer do sol (Unsplash via Wikimedia Commons, licença livre)
import json as _json
PIL = _json.load(open(D + '/3d/pilares.json'))

NAVY, NAVY2, CRE, GOLD, GOLD_D = '#15202B', '#1D2A38', '#F3EBDD', '#E2A84B', '#B7731C'
ANO = '2027'
IGREJA = 'Igreja Pentecostal Deus é Amor'
END1 = 'Av. VP2-A, 1885 · Nova Contagem'
END2 = 'Contagem - MG'
PASTOR = 'Pb. Sebastião'

# ícones de linha (viewBox 24×24), mesmo traço em todos
ICON = {
    'saude': '<path d="M12 20.5s-7.5-4.6-9.2-9C1.6 8 3.7 4.6 7.1 4.6c2 0 3.5 1.2 4.9 3 1.4-1.8 2.9-3 4.9-3 3.4 0 5.5 3.4 4.3 6.9-1.7 4.4-9.2 9-9.2 9z"/>'
             '<path d="M4.2 12.2h3.6l1.6-3 2.8 5.6 1.9-3.6 1 1h4.6"/>',
    'familia': '<path d="M3 11.2 12 4l9 7.2"/><path d="M5.2 9.6V20h13.6V9.6"/>'
               '<circle cx="9.6" cy="12.4" r="1.5"/><circle cx="14.4" cy="12.4" r="1.5"/>'
               '<path d="M7.4 18.2c.3-1.9 1.1-3 2.2-3s1.9 1.1 2.2 3"/><path d="M12.2 18.2c.3-1.9 1.1-3 2.2-3s1.9 1.1 2.2 3"/>',
    'financas': '<ellipse cx="9" cy="6.5" rx="5.5" ry="2"/><path d="M3.5 6.5v3c0 1.1 2.5 2 5.5 2s5.5-.9 5.5-2v-3"/>'
                '<path d="M3.5 9.5v3c0 1.1 2.5 2 5.5 2s5.5-.9 5.5-2"/><path d="M3.5 12.5v3c0 1.1 2.5 2 5.5 2 1.2 0 2.3-.1 3.2-.4"/>'
                '<path d="M15 20l5.5-5.5"/><path d="M16.6 14.5h3.9v3.9"/>',
    'deus': '<path d="M12 6.4C9.8 4.9 6.8 4.4 3 4.4v13.8c3.8 0 6.8.5 9 2 2.2-1.5 5.2-2 9-2V4.4c-3.8 0-6.8.5-9 2z"/>'
            '<path d="M12 6.4v13.8"/><path d="M16.6 7.6v5.6"/><path d="M14.8 9.4h3.6"/>',
}
PILARES = [('saude', 'SAÚDE'), ('familia', 'FAMÍLIA'), ('financas', 'FINANÇAS'), ('deus', 'VIDA COM DEUS')]


def icon(k, x, y, s, cor, sw=1.4):
    return (f'<g transform="translate({x - s / 2:.2f},{y - s / 2:.2f}) scale({s / 24:.4f})" fill="none" stroke="{cor}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{ICON[k]}</g>')


FONTS = f'''
@font-face{{font-family:Anton;src:url("file://{F}Anton-Regular.ttf")}}
@font-face{{font-family:Serif;src:url("file://{F}InstrumentSerif-Regular.ttf")}}
@font-face{{font-family:SerifIt;src:url("file://{F}InstrumentSerif-Italic.ttf")}}
@font-face{{font-family:Inter;src:url("file://{F}Inter.ttf")}}
'''

CW, CH = 148.5, 210.0                         # cartão A5 (mm)


def grade(cor, op_fino, op_forte):
    g = []
    for i in range(0, 149, 5):
        g.append(f'<line x1="{i}" y1="0" x2="{i}" y2="{CH}" stroke="{cor}" stroke-width="{.12 if i % 25 else .22}" opacity="{op_fino if i % 25 else op_forte}"/>')
    for j in range(0, 211, 5):
        g.append(f'<line x1="0" y1="{j}" x2="{CW}" y2="{j}" stroke="{cor}" stroke-width="{.12 if j % 25 else .22}" opacity="{op_fino if j % 25 else op_forte}"/>')
    return ''.join(g)


def cota_v(x, y0, y1, txt, cor, op=.55):
    """linha de cota vertical (desenho técnico) com texto girado."""
    m = (y0 + y1) / 2
    return (f'<g opacity="{op}" stroke="{cor}" stroke-width=".2" fill="{cor}">'
            f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}"/>'
            f'<line x1="{x - 1.6}" y1="{y0}" x2="{x + 1.6}" y2="{y0}"/><line x1="{x - 1.6}" y1="{y1}" x2="{x + 1.6}" y2="{y1}"/>'
            f'<path d="M{x} {y0} l-.8 2.2 h1.6z" stroke="none"/><path d="M{x} {y1} l-.8 -2.2 h1.6z" stroke="none"/>'
            f'<rect x="{x - 1.9}" y="{m - 9}" width="3.8" height="18" fill="{NAVY}" stroke="none"/>'
            f'<text x="{x}" y="{m}" transform="rotate(-90 {x} {m})" text-anchor="middle" dominant-baseline="central" '
            f'font-family="Inter" font-size="2.2" letter-spacing=".5" stroke="none">{txt}</text></g>')


def casa(cor, ouro, x0=17, x1=131.5, traco=False):
    """fachada da casa: frontão com o ano, entablamento, 4 pilares (as 4 áreas), degraus e a rocha."""
    s = []
    cx = (x0 + x1) / 2
    yP, yE0, yE1, yC0, yC1, yS = 70, 95, 103, 103, 150, 150
    # frontão
    s.append(f'<path d="M{x0 - 3} {yE0} L{cx} {yP} L{x1 + 3} {yE0} Z" fill="none" stroke="{cor}" stroke-width=".45"/>')
    s.append(f'<path d="M{x0 + 4} {yE0 - 2.2} L{cx} {yP + 5.2} L{x1 - 4} {yE0 - 2.2} Z" fill="none" stroke="{cor}" stroke-width=".2" opacity=".6"/>')
    s.append(f'<text x="{cx}" y="{yE0 - 4.6}" text-anchor="middle" font-family="Anton" font-size="13.5" letter-spacing="1.2" fill="{ouro}">{ANO}</text>')
    # entablamento (arquitrave + friso)
    s.append(f'<rect x="{x0 - 3}" y="{yE0}" width="{x1 - x0 + 6}" height="{yE1 - yE0}" fill="none" stroke="{cor}" stroke-width=".45"/>')
    s.append(f'<line x1="{x0 - 1}" y1="{yE0 + 3.2}" x2="{x1 + 1}" y2="{yE0 + 3.2}" stroke="{cor}" stroke-width=".18" opacity=".6"/>')
    if not traco:
        s.append(f'<text x="{cx}" y="{yE1 - 1.2}" text-anchor="middle" font-family="Inter" font-weight="600" font-size="2.1" letter-spacing="1.6" fill="{cor}" opacity=".8">SOBRE A ROCHA</text>')
    # pilares
    n = 4
    pw = 13.0
    gap = (x1 - x0 - n * pw) / (n - 1)
    for i, (k, nome) in enumerate(PILARES):
        px = x0 + i * (pw + gap)
        pcx = px + pw / 2
        s.append(f'<rect x="{px - 1.2}" y="{yC0}" width="{pw + 2.4}" height="2.4" fill="none" stroke="{cor}" stroke-width=".35"/>')   # capitel
        s.append(f'<rect x="{px}" y="{yC0 + 2.4}" width="{pw}" height="{yC1 - yC0 - 4.8}" fill="none" stroke="{cor}" stroke-width=".4"/>')
        s.append(f'<rect x="{px - 1.2}" y="{yC1 - 2.4}" width="{pw + 2.4}" height="2.4" fill="none" stroke="{cor}" stroke-width=".35"/>')  # base
        if traco:
            continue
        s.append(f'<circle cx="{pcx}" cy="{yC0 + 9.5}" r="5.2" fill="{NAVY if cor == CRE else "none"}" stroke="{ouro}" stroke-width=".3"/>')
        s.append(icon(k, pcx, yC0 + 9.5, 6.6, ouro, 1.5))
        # nome no fuste, de baixo para cima
        ty = (yC0 + 17 + yC1 - 4) / 2
        s.append(f'<text x="{pcx}" y="{ty}" transform="rotate(-90 {pcx} {ty})" text-anchor="middle" dominant-baseline="central" '
                 f'font-family="Inter" font-weight="700" font-size="2.35" letter-spacing=".45" fill="{cor}">{nome}</text>')
    # degraus
    for j, d in enumerate((0, 2.6, 5.2)):
        s.append(f'<rect x="{x0 - 5 - j * 2.5}" y="{yS + d}" width="{x1 - x0 + 10 + j * 5}" height="2.6" fill="none" stroke="{cor}" stroke-width=".35"/>')
    # a rocha: bloco de pedra irregular, dentro da moldura, com fendas (desenho técnico de corte em pedra)
    yR = yS + 7.8
    L, Rr = x0 - 7, x1 + 7
    pts = [(L, yR), (Rr, yR), (Rr + 1.5, yR + 4), (Rr - 2, yR + 9), (Rr - 9, yR + 14.5), (cx + 26, yR + 13), (cx + 12, yR + 17.5),
           (cx - 8, yR + 15), (cx - 24, yR + 18), (L + 14, yR + 14), (L + 3, yR + 9.5), (L - 1.5, yR + 4)]
    s.append('<path d="M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts) + f' Z" fill="none" stroke="{cor}" stroke-width=".45"/>')
    fend = ['M{0} {1} l4 3.2 l-1.5 3.6 l3.4 3'.format(L + 16, yR), 'M{0} {1} l-2.6 4 l3 3.4'.format(cx - 10, yR),
            'M{0} {1} l3 3.6 l-1 4.2 l4 2.4'.format(cx + 14, yR), 'M{0} {1} l-3.4 3 l1.2 3.8'.format(Rr - 14, yR),
            'M{0} {1} l5 -.8 l3.5 1.6'.format(L + 6, yR + 8.4), 'M{0} {1} l6 1 l4 -1.2'.format(cx + 22, yR + 7.4)]
    for f_ in fend:
        s.append(f'<path d="{f_}" fill="none" stroke="{cor}" stroke-width=".2" opacity=".6"/>')
    return ''.join(s)


def selo(cor, fundo, y=191.5):
    """carimbo/legenda da planta (title block): igreja, endereço com bairro e pastor."""
    x0, x1, h = 12, 136.5, 11.0
    s = [f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="{h}" fill="{fundo}" stroke="{cor}" stroke-width=".3"/>',
         f'<line x1="{x0 + 16}" y1="{y}" x2="{x0 + 16}" y2="{y + h}" stroke="{cor}" stroke-width=".2"/>',
         f'<line x1="{x1 - 33}" y1="{y}" x2="{x1 - 33}" y2="{y + h}" stroke="{cor}" stroke-width=".2"/>',
         f'<image href="file://{LOGO}" x="{x0 + 2.8}" y="{y + .8}" width="10" height="9.4"/>',
         f'<text x="{x0 + 19}" y="{y + 4.0}" font-family="Inter" font-weight="700" font-size="2.6" fill="{cor}">{IGREJA}</text>',
         f'<text x="{x0 + 19}" y="{y + 7.0}" font-family="Inter" font-size="2.3" fill="{cor}" opacity=".85">{END1}</text>',
         f'<text x="{x0 + 19}" y="{y + 9.8}" font-family="Inter" font-size="2.3" fill="{cor}" opacity=".85">{END2}</text>',
         f'<text x="{x1 - 31}" y="{y + 4.2}" font-family="Inter" font-size="1.8" letter-spacing=".5" fill="{cor}" opacity=".7">PASTOR RESPONSÁVEL</text>',
         f'<text x="{x1 - 31}" y="{y + 8.8}" font-family="SerifIt" font-size="4.6" fill="{cor}">{PASTOR}</text>']
    return ''.join(s)


HX, HZ = 74.25, 103.0      # ponto de fuga da estrada = onde o sol nasce = onde a casa fica (mm)


def frente():
    """foto da estrada ao nascer do sol; a casa sobre a rocha em traço de arquiteto no horizonte, na frente do sol;
    linhas de fuga ligam o começo da estrada ao objetivo. Título em cima; versículo, 4 pilares e carimbo embaixo."""
    k = 35 / 114.5                                   # escala do desenho da casa
    tx, ty = HX - k * 74.25, HZ - k * 157.8
    s = [f'<image href="file://{FUNDO}" x="0" y="0" width="{CW}" height="{CH}" preserveAspectRatio="xMidYMid slice"/>',
         f'<linearGradient id="gt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101924" stop-opacity=".82"/>'
         f'<stop offset=".32" stop-color="#101924" stop-opacity=".25"/><stop offset=".45" stop-color="#101924" stop-opacity="0"/>'
         f'<stop offset=".7" stop-color="#101924" stop-opacity="0"/><stop offset=".86" stop-color="#0d141d" stop-opacity=".78"/>'
         f'<stop offset="1" stop-color="#0d141d" stop-opacity=".95"/></linearGradient>',
         f'<rect width="{CW}" height="{CH}" fill="url(#gt)"/>',
         '<filter id="brilho" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation=".6" result="b"/>'
         '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
         '<style>.traco path,.traco rect,.traco line{stroke-width:.8}</style>',
         f'<g class="traco" filter="url(#brilho)" transform="translate({tx:.3f},{ty:.3f}) scale({k:.4f})">{casa(CRE, GOLD, traco=True)}</g>',
         f'<rect x="6" y="6" width="{CW - 12}" height="{CH - 12}" fill="none" stroke="{CRE}" stroke-width=".3" opacity=".6"/>',
         f'<text x="12" y="13.6" font-family="Inter" font-weight="600" font-size="2.2" letter-spacing="1" fill="{CRE}" opacity=".75">PROJETO Nº {ANO}</text>',
         f'<text x="{CW - 12}" y="13.6" text-anchor="end" font-family="Inter" font-weight="600" font-size="2.2" letter-spacing="1" fill="{CRE}" opacity=".75">ESCALA 1 : 365</text>',
         f'<text x="{CW / 2 - 36}" y="30" font-family="SerifIt" font-size="11" fill="{CRE}">Meu</text>',
         f'<text x="{CW / 2}" y="54" text-anchor="middle" font-family="Anton" font-size="27" letter-spacing="1.4" fill="{CRE}">PROJETO</text>',
         f'<text x="{CW / 2 + 33}" y="63.5" text-anchor="middle" font-family="SerifIt" font-size="15" fill="{GOLD}">de vida</text>',
         f'<text x="{CW / 2}" y="160.5" text-anchor="middle" font-family="SerifIt" font-size="4.4" fill="{CRE}">“…edificou a sua casa sobre a rocha.”</text>',
         f'<text x="{CW / 2}" y="165" text-anchor="middle" font-family="Inter" font-weight="600" font-size="2" letter-spacing="1.2" fill="{GOLD}">MATEUS 7:24</text>']
    # os 4 pilares do projeto
    xs = [27, 58, 90.5, 121.5]
    for (kk, nome), x in zip(PILARES, xs):
        s.append(f'<circle cx="{x}" cy="176" r="4.4" fill="#0d141dcc" stroke="{GOLD}" stroke-width=".3"/>')
        s.append(icon(kk, x, 176, 5.6, GOLD, 1.5))
        s.append(f'<text x="{x}" y="185" text-anchor="middle" font-family="Inter" font-weight="700" font-size="2.4" letter-spacing=".7" fill="{CRE}">{nome}</text>')
    s.append(selo(CRE, '#0d141dcc', 192.5))
    return ''.join(s)


PERGUNTAS = {
    'saude': 'Que cuidado vou ter com o corpo que Deus me deu?',
    'familia': 'O que eu quero ver acontecer na minha casa?',
    'financas': 'Que metas vou buscar e o que vou entregar nas mãos de Deus?',
    'deus': 'Como vou buscar mais a presença de Deus este ano?',
}


def verso():
    """papel claro para escrever: convite + 4 pilares com pergunta-guia + versículo do ano + nome e data."""
    INK = NAVY2
    s = [f'<rect width="{CW}" height="{CH}" fill="#F4EEE3"/>',
         f'<image href="file://{tex_cla}" x="0" y="0" width="{CW}" height="{CH}" preserveAspectRatio="xMidYMid slice" style="mix-blend-mode:multiply" opacity=".5"/>',
         grade('#7E9BB8', .14, .26),
         f'<rect x="6" y="6" width="{CW - 12}" height="{CH - 12}" fill="none" stroke="{INK}" stroke-width=".3" opacity=".7"/>',
         f'<text x="12" y="13.6" font-family="Inter" font-weight="600" font-size="2.2" letter-spacing="1" fill="{INK}" opacity=".7">PROJETO Nº {ANO} · FOLHA 2</text>',
         f'<text x="{CW - 12}" y="13.6" text-anchor="end" font-family="Inter" font-weight="600" font-size="2.2" letter-spacing="1" fill="{INK}" opacity=".7">ESCALA 1 : 365</text>',
         f'<text x="12" y="26" font-family="SerifIt" font-size="9" fill="{INK}">O que você vai</text>',
         f'<text x="12" y="40.5" font-family="Anton" font-size="13.5" letter-spacing=".6" fill="{INK}">CONSTRUIR EM <tspan fill="{GOLD_D}">{ANO}?</tspan></text>',
         f'<text x="12" y="47" font-family="Inter" font-size="2.55" fill="{INK}" opacity=".85">Escreva com calma, ore sobre cada área e guarde este papel na sua Bíblia.</text>',
         f'<text x="12" y="50.8" font-family="Inter" font-size="2.55" fill="{INK}" opacity=".85">Em dezembro, releia e agradeça pelo que Deus construiu.</text>',
         f'<line x1="12" y1="55" x2="{CW - 12}" y2="55" stroke="{INK}" stroke-width=".35"/>']
    y = 59.5
    bh = 28.4
    for k, nome in PILARES:
        s.append(f'<circle cx="16.4" cy="{y + 3.6}" r="3.6" fill="none" stroke="{GOLD_D}" stroke-width=".3"/>')
        s.append(icon(k, 16.4, y + 3.6, 4.6, INK, 1.6))
        s.append(f'<text x="22.6" y="{y + 5.4}" font-family="Anton" font-size="5" letter-spacing=".8" fill="{INK}">{nome}</text>')
        s.append(f'<text x="{CW - 12}" y="{y + 5.2}" text-anchor="end" font-family="SerifIt" font-size="3.5" fill="{INK}" opacity=".85">{PERGUNTAS[k]}</text>')
        for li in range(3):
            ly = y + 13 + li * 5.4
            s.append(f'<line x1="12" y1="{ly}" x2="{CW - 12}" y2="{ly}" stroke="{INK}" stroke-width=".18" opacity=".55"/>')
        y += bh
    y = 177.5
    s.append(f'<text x="12" y="{y}" font-family="Inter" font-weight="700" font-size="2.3" letter-spacing=".8" fill="{GOLD_D}">MEU VERSÍCULO PARA {ANO}</text>')
    s.append(f'<line x1="63" y1="{y + .3}" x2="{CW - 12}" y2="{y + .3}" stroke="{INK}" stroke-width=".25"/>')
    y = 185.5
    s.append(f'<text x="12" y="{y}" font-family="Inter" font-weight="700" font-size="2.3" letter-spacing=".8" fill="{INK}">NOME</text>')
    s.append(f'<line x1="24.5" y1="{y + .3}" x2="98" y2="{y + .3}" stroke="{INK}" stroke-width=".25"/>')
    s.append(f'<text x="102" y="{y}" font-family="Inter" font-weight="700" font-size="2.3" letter-spacing=".8" fill="{INK}">DATA</text>')
    s.append(f'<text x="{CW - 12}" y="{y}" text-anchor="end" font-family="Inter" font-size="2.6" fill="{INK}" opacity=".6">____ / ____ / {ANO}</text>')
    s.append(selo(INK, '#F4EEE3', 191.5))
    return ''.join(s)


def pagina(card, nome):
    corte = ''.join(f'<line x1="{CW}" y1="{a}" x2="{CW}" y2="{b}" stroke="#888" stroke-width=".2"/>' for a, b in ((0, 3), (CH - 3, CH)))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210">'
           f'<g>{card}</g><g transform="translate({CW},0)">{card}</g>{corte}</svg>')
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{FONTS}@page{{size:297mm 210mm;margin:0}}html,body{{margin:0;padding:0}}svg{{display:block}}</style></head><body>{svg}</body></html>'
    p = os.path.join(OUT, nome + '.html')
    open(p, 'w').write(html)
    return p


if __name__ == '__main__':
    pages = [pagina(frente(), 'frente'), pagina(verso(), 'verso')]
    js = f'''
const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch();
  const p = await b.newPage({{ viewport: {{ width: 1123, height: 794 }}, deviceScaleFactor: 3.125 }});
  for (const n of ['frente', 'verso']) {{
    await p.goto('file://{OUT}/' + n + '.html'); await p.waitForTimeout(600);
    await p.screenshot({{ path: '{OUT}/' + n + '_A4_300dpi.png' }});
    await p.pdf({{ path: '{OUT}/' + n + '.pdf', width: '297mm', height: '210mm', printBackground: true }});
  }}
  await b.close();
}})();'''
    open(os.path.join(OUT, 'render.js'), 'w').write(js)
    subprocess.run(['node', os.path.join(OUT, 'render.js')], check=True, cwd=R)
    # PDF único frente+verso para a gráfica
    subprocess.run(['python3', '-c', f'''
from pypdf import PdfWriter
w = PdfWriter()
for n in ("frente", "verso"): w.append("{OUT}/" + n + ".pdf")
w.write("{OUT}/projeto-de-vida-{ANO}_A4_frente-e-verso.pdf")'''])
    print('ok')
