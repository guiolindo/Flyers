// Projetor "Culto Gratidão" (27/12/2026), 1920x1080, fundo preto. Identidade do flyer da cliente: ouro, fita, coroa, rabisco de pincel.
// uso: node projetor/gratidao/banner.js <saida.png>
const { chromium } = require('playwright');
let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
// pincel seco: muitas cerdas paralelas; as de fora falham e acabam antes
function pincel(pts, larg, cor, n = 46, seco = .5) {
  // pts: curva Catmull-Rom amostrada
  const P = []; for (let i = 0; i < pts.length - 1; i++) { const [a, b, c, d] = [pts[Math.max(0, i - 1)], pts[i], pts[i + 1], pts[Math.min(pts.length - 1, i + 2)]];
    for (let t = 0; t < 1; t += 1 / 26) { const f = k => .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t * t * t); P.push([f(0), f(1)]); } }
  const N = P.map((p, i) => { const q = P[Math.min(P.length - 1, i + 1)], r = P[Math.max(0, i - 1)]; const dx = q[0] - r[0], dy = q[1] - r[1], l = Math.hypot(dx, dy) || 1; return [-dy / l, dx / l]; });
  let o = ''; for (let j = 0; j < n; j++) { const u = (j + .5) / n * 2 - 1, e = Math.abs(u), k = larg / 2 * u; const ini = Math.floor(P.length * .035 * rnd() * (.3 + e)), fim = P.length - Math.floor(P.length * (.02 + .16 * rnd() * (.25 + e)));
    let d = '', on = true, z = 0; for (let i = ini; i < fim; i++) { const g = i / P.length; if (z-- <= 0) { on = rnd() > seco * (.10 + .75 * e * e) * (.35 + 1.1 * g); z = 5 + rnd() * 22; } const w = k * (.93 + .07 * Math.sin(i * .11 + j)); const x = P[i][0] + N[i][0] * w, y = P[i][1] + N[i][1] * w; d += (on && d && !d.endsWith('|') ? 'L' : 'M') + x.toFixed(1) + ' ' + y.toFixed(1); }
    o += `<path d="${d}" fill="none" stroke="${cor}" stroke-width="${(larg / n * 1.9).toFixed(2)}" stroke-linecap="round" opacity="${(.86 + .14 * rnd()).toFixed(2)}"/>`; }
  return o;
}
let po = ''; for (let i = 0; i < 230; i++) { const lado = rnd() < .5, x = lado ? rnd() ** 1.6 * 620 : 1920 - rnd() ** 1.6 * 620, y = lado ? 1080 - rnd() ** 1.5 * 620 : rnd() ** 1.5 * 620; po += `<circle cx="${x.toFixed(0)}" cy="${y.toFixed(0)}" r="${(.6 + rnd() ** 4 * 2.6).toFixed(1)}" fill="#ffc64a" opacity="${(.15 + .55 * rnd()).toFixed(2)}"/>`; }
const LOGO = require('fs').readFileSync(__dirname + '/../../assets/logo-ipda-oficial.png').toString('base64');   // IPDA oficial, com borda
const T = { x: 250, y: 700, w: 1420 };                    // título: linha de base e largura
const html = `<!doctype html><meta charset=utf8><style>*{margin:0}body{background:#000;width:1920px;height:1080px;overflow:hidden}svg{position:absolute;inset:0}</style>
<svg width=1920 height=1080 viewBox="0 0 1920 1080"><defs>
<linearGradient id=ouro x1=0 y1=0 x2=0 y2=1><stop offset=0 stop-color="#FFD257"/><stop offset=.30 stop-color="#FFB81E"/><stop offset=.52 stop-color="#D98A0A"/><stop offset=.66 stop-color="#F2A413"/><stop offset=1 stop-color="#FFC63C"/></linearGradient>
<radialGradient id=g1><stop offset=0 stop-color="#ffa914" stop-opacity=.20 /><stop offset=.5 stop-color="#ff9a00" stop-opacity=.06 /><stop offset=1 stop-color="#ff9a00" stop-opacity=0 /></radialGradient>
<filter id=grao x=-2% y=-2% width=104% height=104%><feTurbulence type=fractalNoise baseFrequency=.75 numOctaves=2 seed=4 result=n /><feColorMatrix in=n type=matrix values="0 0 0 0 1  0 0 0 0 .86  0 0 0 0 .45  0 0 0 3.2 -1.75" result=p /><feComposite in=p in2=SourceGraphic operator=in result=q /><feComponentTransfer in=q result=q2><feFuncA type=linear slope=.42 /></feComponentTransfer><feMerge><feMergeNode in=SourceGraphic /><feMergeNode in=q2 /></feMerge></filter>
<filter id=som x=-20% y=-40% width=140% height=200%><feDropShadow dx=6 dy=12 stdDeviation=9 flood-color="#000" flood-opacity=.75 /></filter>
</defs>
<ellipse cx=1830 cy=60 rx=620 ry=460 fill="url(#g1)"/><ellipse cx=70 cy=1040 rx=620 ry=430 fill="url(#g1)"/>${po}
<g>${pincel([[1790, -60], [1716, 40], [1758, 74], [1880, -4], [1980, -70]], 30, '#E79A0C')}${pincel([[1990, 60], [1872, 150], [1806, 246], [1846, 276], [1930, 214], [1990, 150]], 34, '#E79A0C')}${pincel([[-50, 720], [40, 690], [92, 716], [70, 800], [88, 916], [150, 968]], 34, '#E79A0C')}${pincel([[-60, 860], [-6, 930], [22, 1030], [60, 1110]], 32, '#E79A0C')}</g>
<g id=tit filter="url(#grao)"><text id=t x="${T.x}" y="${T.y}" font-family="Anton" font-size=470 fill="url(#ouro)">GRATIDAO</text></g>
<g id=til></g><g id=coroa></g>
<g id=fita filter="url(#som)"></g>
<text id=v x="${T.x}" y=804 font-family="Oswald" font-weight=500 font-size=74 fill="#FFF6E4">“cantem com gratidão a Deus em seu coração”</text>
<image href="data:image/png;base64,${LOGO}" x=883 y=882 width=154 height=150 /><g id=ref></g></svg>`;
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.setContent(html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  const m = await p.evaluate(T => {
    const t = document.getElementById('t'); let bb = t.getBBox(); const L = [...'GRATIDAO'].map((c, i) => { const e = t.getExtentOfChar(i); return [e.x, e.width]; }); const sx = T.w / (t.getComputedTextLength());
    t.setAttribute('transform', `translate(${T.x} 0) scale(${sx} 1) translate(${-T.x} 0)`); const f = i => [T.x + (L[i][0] - T.x) * sx, L[i][1] * sx];
    const v = document.getElementById('v'); return { sx, A: f(6), O: f(7), vw: v.getComputedTextLength(), fam: getComputedStyle(t).fontFamily, ok: [document.fonts.check('40px Anton'), document.fonts.check('500 40px Oswald')] };
  }, T);
  console.log(JSON.stringify(m));
  const topo = T.y - 470 * .728 * 1.19;                       // topo das maiúsculas da Anton
  const ca = m.A[0] + m.A[1] / 2, co = m.O[0] + m.O[1] / 2;
  s = 21; const til = pincel([[ca - 82, topo - 26], [ca - 44, topo - 62], [ca + 2, topo - 48], [ca + 42, topo - 36], [ca + 84, topo - 74]], 40, '#FFC63C', 46, .10);
  const cx = co + 40, cy = topo - 58;
  const cor = `<g transform="translate(${cx} ${cy}) rotate(13) scale(.94)" fill="none" stroke="#FFC63C" stroke-width=8 stroke-linecap=round stroke-linejoin=round><path d="M-82 34 L-96 -50 L-46 0 L-2 -76 L42 0 L94 -48 L80 36 C30 22 -32 22 -82 34Z"/><g fill="#FFC63C"><circle cx=-97 cy=-56 r=6 /><circle cx=-2 cy=-84 r=6 /><circle cx=96 cy=-54 r=6 /></g><path d="M118 30 L148 18 M120 56 L154 58 M108 80 L134 98" stroke-width=7 /></g>`;
  s = 5;
  const W = 372, H = 132, den = (x, sent) => Array.from({ length: 11 }, (_, i) => `${x + (i % 2 ? sent * (5 + rnd() * 6) : 0)} ${sent > 0 ? i * H / 10 : H - i * H / 10}`).join(' L');
  const fita = `<g transform="translate(${T.x + 40} ${topo - 96}) rotate(-7)"><path d="M0 0 L${den(W, 1)} L${den(0, -1)}Z" fill="#FCE3AE"/><path d="M0 0 L${W} 0 L${W} 20 L0 26Z" fill="#fff" opacity=.22 /><text x=${W / 2} y=96 text-anchor=middle font-family="Archivo Black" font-size=104 letter-spacing=-3 fill="#3A1204">culto</text></g>`;
  await p.evaluate(([til, cor, fita]) => { til && (document.getElementById('til').innerHTML = til); document.getElementById('coroa').innerHTML = cor; document.getElementById('fita').innerHTML = fita; }, [til, cor, fita]);
  // versículo na largura do título; referência em pincelada à direita
  await p.evaluate(T => { const v = document.getElementById('v'); v.setAttribute('font-size', 74 * T.w / v.getComputedTextLength()); }, T);
  s = 33; const x1 = T.x + T.w; const ref = pincel([[x1 - 440, 892], [x1 - 220, 885], [x1 + 6, 879]], 84, '#B87006', 70, .30) + `<text x="${x1 - 216}" y=904 text-anchor=middle font-family="Oswald" font-weight=600 font-size=50 fill="#fff">Colossenses 3:16</text>`;
  await p.evaluate(r => document.getElementById('ref').innerHTML = r, ref);
  await p.screenshot({ path: process.argv[2] }); await b.close();
})();
