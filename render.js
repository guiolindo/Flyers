const { chromium } = require('playwright');
(async () => {
  const [file, name = 'flyer'] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
  await p.goto('file://' + require('path').resolve(file));
  await p.evaluate(() => document.fonts.ready);
  console.log(await p.evaluate(() => document.fonts.check("100px Anton")));
  await p.screenshot({ path: `${name}.png` });
  if(process.env.PDF) await p.pdf({ path: `${name}.pdf`, width: '1080px', height: '1350px', printBackground: true });
  await b.close();
})();
