// 점검 마인드맵: mindmap.json → ../점검_마인드맵.png
// 쓰는 법: PRETENDARD_WOFF2=<폰트 경로> node build_mindmap.cjs
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const HERE = __dirname;
const M = JSON.parse(fs.readFileSync(path.join(HERE, 'mindmap.json'), 'utf8'));
const FONT = process.env.PRETENDARD_WOFF2 || '';
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');

// 상태 표시: 색만으로 구분하지 않게 모양과 글자를 같이 쓴다
const ICON = {
  good: `<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="11" fill="#0aac23"/><path d="M6.5 12.5l3.6 3.6 7.4-8" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  warn: `<svg viewBox="0 0 24 24"><path d="M12 1.5l11 20h-22z" fill="#fbb315"/><path d="M12 9v6" stroke="#191919" stroke-width="2.6" stroke-linecap="round"/><circle cx="12" cy="18.2" r="1.5" fill="#191919"/></svg>`,
  bad: `<svg viewBox="0 0 24 24"><rect x="1" y="1" width="22" height="22" rx="4" fill="#dc3c3d"/><path d="M7 7l10 10M17 7l-10 10" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/></svg>`,
  ask: `<svg viewBox="0 0 24 24"><path d="M12 0.5l11.5 11.5-11.5 11.5-11.5-11.5z" fill="#191919"/><text x="12" y="17" text-anchor="middle" font-size="14" font-weight="800" fill="#fff" font-family="Pretendard,sans-serif">?</text></svg>`,
};
const LABEL = { good: '멀쩡함', warn: '손볼 곳', bad: '망친 곳 · 되돌릴 곳', ask: '작가가 정할 것' };

const branchHtml = (b, i) => `
  <section class="branch" data-i="${i}">
    <h2><span class="no">${i + 1}</span>${esc(b.title)}</h2>
    ${b.note ? `<p class="note">${esc(b.note)}</p>` : ''}
    <ul>${b.leaves.map(l => `<li><span class="ic">${ICON[l.s]}</span><span class="tx">${esc(l.t)}${l.d ? `<small>${esc(l.d)}</small>` : ''}</span></li>`).join('')}</ul>
  </section>`;

const left = M.branches.filter((_, i) => M.left.includes(i));
const right = M.branches.filter((_, i) => !M.left.includes(i));
const idx = b => M.branches.indexOf(b);

const html = `<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
${FONT ? `@font-face{font-family:"Pretendard";src:url("file://${FONT}") format("woff2");font-weight:100 900;}` : ''}
*{box-sizing:border-box}
html,body{margin:0;background:#fff;color:#191919;font-family:"Pretendard","Noto Sans CJK KR","Noto Sans KR",sans-serif}
.wrap{position:relative;width:1200px;padding:0 30px 40px}
header{padding:44px 10px 0}
h1{font-size:50px;font-weight:800;margin:0 0 10px;letter-spacing:-.5px}
.sub{font-size:25px;color:#555;margin:0}
.legend{display:flex;flex-wrap:wrap;gap:12px 34px;margin:26px 10px 0;font-size:23px}
.legend span{display:inline-flex;align-items:center;gap:10px}
.legend svg{width:28px;height:28px}
.rootrow{display:flex;justify-content:center;margin:44px 0 70px}
.root{background:#191919;color:#fff;border-radius:999px;padding:26px 54px;text-align:center}
.root b{display:block;font-size:38px;font-weight:800}
.root i{display:block;font-style:normal;font-size:21px;color:#d5d5d5;margin-top:6px}
.cols{display:flex;gap:40px;align-items:flex-start}
.col{flex:1;display:flex;flex-direction:column;gap:46px}
.branch{border:3px solid #191919;border-radius:22px;padding:0 0 12px;background:#fff}
.branch h2{margin:0;font-size:30px;font-weight:800;padding:18px 22px;border-bottom:3px solid #191919;display:flex;align-items:center;gap:14px;line-height:1.25}
.no{flex:none;width:44px;height:44px;border-radius:50%;background:#191919;color:#fff;font-size:24px;display:inline-flex;align-items:center;justify-content:center}
.note{margin:14px 22px 0;font-size:21px;color:#555;line-height:1.45}
ul{list-style:none;margin:8px 0 0;padding:0 20px}
li{display:flex;gap:14px;padding:13px 0;border-bottom:1px solid #e4e4e4;align-items:flex-start}
li:last-child{border-bottom:0}
.ic{flex:none;width:30px;height:30px;margin-top:2px}.ic svg{width:30px;height:30px;display:block}
.tx{font-size:24px;line-height:1.42;font-weight:600;word-break:keep-all;overflow-wrap:anywhere}
.tx small{display:block;font-size:20px;font-weight:400;color:#555;margin-top:4px;line-height:1.42}
svg.links{position:absolute;left:0;top:0;pointer-events:none}
footer{margin:44px 10px 0;font-size:20px;color:#555;line-height:1.5}
</style></head><body><div class="wrap">
<header><h1>${esc(M.title)}</h1><p class="sub">${esc(M.sub)}</p>
<div class="legend">${Object.keys(ICON).map(k => `<span>${ICON[k]}${LABEL[k]}</span>`).join('')}</div></header>
<div class="rootrow"><div class="root"><b>${esc(M.root)}</b><i>${esc(M.rootSub)}</i></div></div>
<div class="cols"><div class="col">${left.map(b => branchHtml(b, idx(b))).join('')}</div><div class="col">${right.map(b => branchHtml(b, idx(b))).join('')}</div></div>
<footer>${esc(M.foot)}</footer>
<svg class="links" xmlns="http://www.w3.org/2000/svg"></svg>
</div>
<script>
(function(){
  const wrap=document.querySelector('.wrap'), svg=document.querySelector('svg.links');
  const W=wrap.offsetWidth, H=wrap.offsetHeight; svg.setAttribute('width',W); svg.setAttribute('height',H);
  const wr=wrap.getBoundingClientRect(), r=document.querySelector('.root').getBoundingClientRect();
  const rx=r.left-wr.left+r.width/2, ry=r.bottom-wr.top;
  let d='';
  document.querySelectorAll('.col').forEach((col,ci)=>{
    const secs=[...col.querySelectorAll('.branch')];
    // 가운데 등뼈에서 가지로: 등뼈는 두 단 사이 틈으로 내려간다
    secs.forEach(s=>{
      const b=s.getBoundingClientRect(); const h=s.querySelector('h2').getBoundingClientRect();
      const ty=h.top-wr.top+h.height/2, tx=ci===0? b.right-wr.left : b.left-wr.left;
      d+='<path d="M'+rx+','+ry+' V'+(ty-18)+' Q'+rx+','+ty+' '+(rx+(ci===0?-18:18))+','+ty+' H'+tx+'" fill="none" stroke="#191919" stroke-width="3"/>';
      d+='<circle cx="'+tx+'" cy="'+ty+'" r="7" fill="#191919"/>';
    });
  });
  svg.innerHTML=d;
})();
</script></body></html>`;

(async () => {
  const out = path.join(HERE, '..', '점검_마인드맵.png');
  fs.writeFileSync(path.join(HERE, '점검_마인드맵.html'), html);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 1600 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.join(HERE, '점검_마인드맵.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  // 글꼴이 늦게 붙어 줄 자리가 바뀌었을 수 있으니 한 번 더 그린다
  await p.reload(); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  const el = await p.$('.wrap');
  await el.screenshot({ path: out });
  await b.close();
  console.log('ok', out);
})();
