// 관계도 PNG 두 장 뽑기: node render.cjs  (playwright가 있어야 함)
// 결과: 관계도_마인드맵.png, 관계도_거미줄.png (2600×2600)
const path = require('path');
const fs = require('fs');
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { console.error('playwright가 없습니다. 그림은 index.html을 브라우저로 열어 확인하세요.'); process.exit(1); }
const DIR = __dirname;
const FONT = process.env.PRETENDARD_WOFF2 || '';
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 2600, height: 2600 }, deviceScaleFactor: 1 });
  for (const [view, out] of [['mindmap', '관계도_마인드맵.png'], ['web', '관계도_거미줄.png']]) {
    const url = 'file://' + path.join(DIR, 'index.html') + '?print=' + view;
    await p.goto(url);
    if (FONT && fs.existsSync(FONT)) await p.addStyleTag({ content: `@font-face{font-family:"Pretendard Variable";src:url("file://${FONT}") format("woff2");font-weight:45 920}` });
    await p.waitForFunction(() => window.__ready === true, null, { timeout: 30000 });
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(400);
    await (await p.$('#fig')).screenshot({ path: path.join(DIR, out) });
    console.log('저장', out);
  }
  await b.close();
})();
