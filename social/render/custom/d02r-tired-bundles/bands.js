const path = require('path'), fs = require('fs');
const R = path.resolve(__dirname, '../..');
const { chromium } = require(path.join(R, 'node_modules/playwright-core'));
const { chromePath } = require(path.join(R, 'doc.js'));
const bands = [
  ['b1', 'iEatz asked what kind<br>of <em>tired</em> I am.'],
  ['b2', 'New parent on a budget.<br>Rude. <em>Accurate.</em>'],
  ['b3', 'Seven recipes. Calories<br>counted. <em>No judgment.</em>'],
  ['b4', 'Pick yours.<br><em>Free on iOS and Android.</em>'],
];
(async () => {
  const b = await chromium.launch({ executablePath: chromePath(), args: ['--no-sandbox', '--force-color-profile=srgb'] });
  for (const [name, html] of bands) {
    const p = await b.newPage({ viewport: { width: 1080, height: 500 }, deviceScaleFactor: 1 });
    const doc = `<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="file://${R}/fonts.css">
    <style>html,body{margin:0;width:1080px;height:500px;background:#0E4A2A}
    h1{position:absolute;left:64px;right:64px;bottom:44px;margin:0;font-family:"Instrument Serif",serif;font-weight:400;font-size:98px;line-height:0.98;letter-spacing:-0.015em;color:#F5F2EA}
    em{font-style:italic;color:#9FE4B3}</style></head><body><h1>${html}</h1></body></html>`;
    const f = path.join(__dirname, name + '.html'); fs.writeFileSync(f, doc);
    await p.goto('file://' + f, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(__dirname, name + '.png') }); await p.close();
  }
  await b.close();
})();
