// render de tela cheia (projetor): node render_tela.js arquivo.html saida.png [largura] [altura]
const { chromium } = require('playwright');
(async () => {
  const [file, out, w = 1920, h = 1080] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
  await p.goto('file://' + require('path').resolve(file));
  await p.evaluate(() => document.fonts.ready);
  console.log('fontes ok:', await p.evaluate(() => document.fonts.check('100px "Abril Fatface"') && document.fonts.check('100px Anton')));
  await p.screenshot({ path: out, omitBackground: !!process.env.TRANSP });
  await b.close();
})();
