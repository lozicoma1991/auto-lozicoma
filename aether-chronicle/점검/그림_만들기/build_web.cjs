// 작동 거미줄: 시작 설정 다섯 → 첫 막 인물 → 28인 · 사건표
// 쓰는 법: PRETENDARD_WOFF2=<폰트 경로> node build_web.cjs  → ../작동_거미줄.png
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const HERE = __dirname;
const DATA = JSON.parse(fs.readFileSync(path.join(HERE, '../../크랙/data.json'), 'utf8'));
const FONT = process.env.PRETENDARD_WOFF2 || '';

// ── 자료 ────────────────────────────────────────────────
const START = [
  { id: 'R1', chip: '황', name: '서열 최하위 황족', sub: '제국 · 보루 사령관', color: '#257de0', x: 620, y: 590, asker: '코넬리아',
    first: ['코넬리아', '렌', '우르키오라', '유페미아', '아글라이아'], voice: ['슈나이젤'] },
  { id: 'R2E', chip: '제', name: '제국군 일등병', sub: '제국 · 강습 전야 참호', color: '#f47230', x: 455, y: 880, asker: '세베루스',
    first: ['세베루스', '유페미아', '제리에', '헤르타'], voice: ['아이젠'] },
  { id: 'R2A', chip: '연', name: '연합군 이등병', sub: '연합 · 해협 조우전', color: '#00b894', x: 745, y: 880, asker: '렌',
    first: ['렌', '우르키오라', '타츠야', '미유키', '헤르타'], voice: ['리본즈'] },
  { id: 'R3', chip: '무', name: '무법 항구 자유 설정', sub: '바빌론 독 · 봉쇄된 주점', color: '#f2a600', x: 455, y: 1520, asker: '시즈카',
    first: ['시즈카', '히자쿠라', '엘멜로이 2세'], voice: ['슈나이젤'] },
  { id: 'R2O', chip: '오', name: '오르비스 일등병', sub: '오르비스 · 해협 방어선', color: '#ee7fac', x: 745, y: 1520, asker: '랜슬롯',
    first: ['랜슬롯', '가웨인', '아서', '프론탈', '레오니다스'], voice: ['다이카쿠'] },
];
const HEROINES = ['유페미아', '미유키', '아서', '아글라이아', '히자쿠라'];

// 둘레 자리: 위 6(이름표는 위) · 아래 6(이름표는 아래) · 왼쪽 8(이름표는 왼쪽) · 오른쪽 8(이름표는 오른쪽) = 28
const L = 112, R = 1088, T = 350, B = 1910, SL = 250, SR = 950;
const topX = [0, 1, 2, 3, 4, 5].map(i => L + (R - L) * i / 5);
const sideY = [0, 1, 2, 3, 4, 5, 6, 7].map(i => T + 195 + i * 165);
const PLACE = {
  // 제국 9: 윗줄 왼쪽 3 + 왼쪽 줄 위 6
  '슈나이젤': [topX[0], T, '재상', 'top'], '유페미아': [topX[1], T, '제3황녀', 'top'], '코넬리아': [topX[2], T, '제2황녀', 'top'],
  '아글라이아': [SL, sideY[0], '의장총관', 'left'], '세베루스': [SL, sideY[1], '제4군단장', 'left'], '제리에': [SL, sideY[2], '대마법사', 'left'],
  '아이젠': [SL, sideY[3], '참모총장', 'left'], '아우렐리우스': [SL, sideY[4], '황제', 'left'], '바론': [SL, sideY[5], '추방귀족', 'left'],
  // 연합 8: 윗줄 오른쪽 3 + 오른쪽 줄 위 5
  '헤르타': [topX[3], T, '수석학자', 'top'], '길버트': [topX[4], T, '최고의장', 'top'], '크루제': [topX[5], T, '특무사령관', 'top'],
  '렌': [SR, sideY[0], '특무사관', 'right'], '우르키오라': [SR, sideY[1], '함대사령관', 'right'], '타츠야': [SR, sideY[2], '특무전략관', 'right'],
  '미유키': [SR, sideY[3], '특무부관', 'right'], '리본즈': [SR, sideY[4], '국방위원장', 'right'],
  // 오르비스 11: 왼쪽 줄 아래 2 + 아랫줄 6 + 오른쪽 줄 아래 3
  '시즈카': [SL, sideY[6], '구호총감', 'left'], '히자쿠라': [SL, sideY[7], '판 주인', 'left'],
  '엘멜로이 2세': [topX[0], B, '유적 해석관', 'bottom'], '뱌쿠야': [topX[1], B, '율령관', 'bottom'], '세키': [topX[2], B, '석판 문지기', 'bottom'],
  '다이카쿠': [topX[3], B, '대수장', 'bottom'], '레오니다스': [topX[4], B, '녹의 자리', 'bottom'], '프론탈': [topX[5], B, '기동대장', 'bottom'],
  '아서': [SR, sideY[5], '근위기사단장', 'right'], '가웨인': [SR, sideY[6], '근위부단장', 'right'], '랜슬롯': [SR, sideY[7], '백기사', 'right'],
};

// 사건표 번호: 노트 글 끝의 ①~⑧, 한 칸을 둘이 쓰면 둘 다 같은 번호를 받는다
const EVENTS = ['첫 전장', '값을 매기는 자리', '포로와 교환', '선 위의 추격', '안개 속의 공조', '휴전의 잔', '큰 승인', '끝을 고르는 날'];
const CIRC = '①②③④⑤⑥⑦⑧';
const ev = {}, shared = {}, noteNo = {};
DATA.notes.forEach((n, i) => {
  const nums = [...new Set((n.info.match(/[①②③④⑤⑥⑦⑧]/g) || []))].sort().join('');
  const people = n.people.map(p => (p === '엘멜로이' ? '엘멜로이 2세' : p));
  people.forEach(p => { const k = Object.keys(PLACE).find(q => q === p || q.replace(/\s/g, '') === p.replace(/\s/g, '') || q.startsWith(p)); if (k) { ev[k] = nums; shared[k] = people.length > 1; noteNo[k] = i + 1; } });
});
const evCount = [...CIRC].map(c => DATA.notes.filter(n => n.info.includes(c)).length);
const missing = Object.keys(PLACE).filter(k => !(k in ev));
if (missing.length) throw new Error('노트를 못 찾은 인물: ' + missing.join(','));

const inFirst = {}, voiceOf = {};
START.forEach(s => { s.first.forEach(p => { (inFirst[p] = inFirst[p] || []).push(s.id); }); s.voice.forEach(p => { (voiceOf[p] = voiceOf[p] || []).push(s); }); });
const late = Object.keys(PLACE).filter(p => !inFirst[p] && !voiceOf[p]);

const face = (name) => {
  const f = path.join(HERE, '얼굴', name.replace(/\s/g, '') + '.jpg');
  return fs.existsSync(f) ? 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64') : null;
};

// ── 그리기 ──────────────────────────────────────────────
const W = 1200, H = 2560, CX = 600, CY = 1200;
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
let defs = '', edges = '', nodes = '';

// 유저 → 시작 설정
START.forEach(s => { edges += `<line x1="${CX}" y1="${CY}" x2="${s.x}" y2="${s.y}" stroke="#b9b9b9" stroke-width="5" stroke-linecap="round"/>`; });

// 시작 설정 → 첫 막 인물 (카드 밑으로 지나가지 않게 굽은 줄 몇 개는 길을 따로 준다)
const VIA = { 'R2E>헤르타': [430, 330], 'R2A>헤르타': [800, 340], 'R2O>프론탈': [850, 1810] };
START.forEach(s => s.first.forEach(p => {
  const [x, y] = PLACE[p];
  const ask = p === s.asker;
  let q = VIA[s.id + '>' + p];
  if (!q) { const mx = (s.x + x) / 2, my = (s.y + y) / 2, dx = mx - CX, dy = my - CY, d = Math.hypot(dx, dy) || 1; q = [mx + dx / d * 26, my + dy / d * 26]; }
  edges += `<path d="M${s.x},${s.y} Q${q[0].toFixed(1)},${q[1].toFixed(1)} ${x},${y}" fill="none" stroke="${s.color}" stroke-width="${ask ? 10 : 3.5}" stroke-linecap="round"/>`;
}));

// 인물 마디
const RAD = 50;
Object.entries(PLACE).forEach(([name, [x, y, role, side]], i) => {
  const img = face(name);
  const askOf = START.find(s => s.asker === name);
  const isLate = late.includes(name);
  const ring = askOf ? askOf.color : (isLate ? '#8a8a8a' : '#c9c9c9');
  const rw = askOf ? 9 : 4;
  defs += `<clipPath id="c${i}"><circle cx="${x}" cy="${y}" r="${RAD}"/></clipPath>`;
  nodes += `<circle cx="${x}" cy="${y}" r="${RAD + 8}" fill="#fff"/>`;
  if (img) nodes += `<image href="${img}" x="${x - RAD}" y="${y - RAD}" width="${RAD * 2}" height="${RAD * 2}" clip-path="url(#c${i})" preserveAspectRatio="xMidYMid slice"/>`;
  else nodes += `<circle cx="${x}" cy="${y}" r="${RAD}" fill="#f1f1f1"/><text x="${x}" y="${y - 2}" text-anchor="middle" font-size="19" font-weight="600" fill="#555">그림</text><text x="${x}" y="${y + 21}" text-anchor="middle" font-size="19" font-weight="600" fill="#555">미정</text>`;
  nodes += `<circle cx="${x}" cy="${y}" r="${RAD + 2}" fill="none" stroke="${ring}" stroke-width="${rw}" ${isLate ? 'stroke-dasharray="7 7"' : ''}/>`;
  // 배지: 히로인 ★ · 반 칸 ½ (가운데 쪽을 피해서 바깥쪽 위에)
  const bx = side === 'right' ? 1 : -1;
  let bi = 0;
  const badge = (inner) => { const ax = x + bx * (40 - bi * 36), ay = y - 42 - (side === 'bottom' || side === 'top' ? 0 : 0); bi++; return `<g transform="translate(${ax},${ay})">${inner}</g>`; };
  if (HEROINES.includes(name)) nodes += badge(`<circle r="17" fill="#191919"/><text y="8" text-anchor="middle" font-size="22" fill="#fff">★</text>`);
  if (shared[name]) nodes += badge(`<circle r="16" fill="#fff" stroke="#191919" stroke-width="2.5"/><text y="7" text-anchor="middle" font-size="18" font-weight="700" fill="#191919">½</text>`);
  // 목소리·명령서로만 나오는 시작 설정: 색 점 + 글자
  (voiceOf[name] || []).forEach((s, k) => {
    const ax = x + (side === 'left' ? 46 : side === 'right' ? -46 : 44 - k * 40), ay = y + (side === 'top' ? 46 : side === 'bottom' ? -46 : 40);
    nodes += `<g transform="translate(${ax},${ay})"><circle r="19" fill="${s.color}" stroke="#fff" stroke-width="4"/><text y="8" text-anchor="middle" font-size="21" font-weight="800" fill="#191919">${s.chip}</text></g>`;
  });
  const T1 = (tx, ty, anchor, t) => `<text x="${tx}" y="${ty}" text-anchor="${anchor}" font-size="29" font-weight="700" fill="#191919" stroke="#fff" stroke-width="7" paint-order="stroke">${esc(t)}</text>`;
  const T2 = (tx, ty, anchor, t, e) => `<text x="${tx}" y="${ty}" text-anchor="${anchor}" font-size="21" fill="#555" stroke="#fff" stroke-width="6" paint-order="stroke">${esc(t)}${e ? ` <tspan font-size="22" fill="#191919" font-weight="600">${e}</tspan>` : ''}</text>`;
  if (side === 'top') { nodes += T1(x, y - RAD - 50, 'middle', name) + T2(x, y - RAD - 20, 'middle', role, ev[name]); }
  else if (side === 'bottom') { nodes += T1(x, y + RAD + 40, 'middle', name) + T2(x, y + RAD + 69, 'middle', role, ev[name]); }
  else {
    const tx = side === 'left' ? x - RAD - 18 : x + RAD + 18, an = side === 'left' ? 'end' : 'start';
    nodes += T1(tx, y - 12, an, name) + T2(tx, y + 16, an, role, '') + `<text x="${tx}" y="${y + 44}" text-anchor="${an}" font-size="23" font-weight="600" fill="#191919" stroke="#fff" stroke-width="6" paint-order="stroke">${ev[name]}</text>`;
  }
});

// 시작 설정 카드
const cardW = 256, cardH = 112;
START.forEach(s => {
  nodes += `<rect x="${s.x - cardW / 2}" y="${s.y - cardH / 2}" width="${cardW}" height="${cardH}" rx="20" fill="#fff" stroke="${s.color}" stroke-width="6"/>`;
  nodes += `<g transform="translate(${s.x - cardW / 2 + 2},${s.y - cardH / 2 + 2})"><circle r="21" fill="${s.color}" stroke="#fff" stroke-width="4"/><text y="8" text-anchor="middle" font-size="22" font-weight="800" fill="#191919">${s.chip}</text></g>`;
  const fs1 = s.name.length > 8 ? 25 : 29;
  nodes += `<text x="${s.x}" y="${s.y - 6}" text-anchor="middle" font-size="${fs1}" font-weight="700" fill="#191919">${esc(s.name)}</text>`;
  nodes += `<text x="${s.x}" y="${s.y + 28}" text-anchor="middle" font-size="19" fill="#555">${esc(s.sub)}</text>`;
});

// 가운데 유저
nodes += `<circle cx="${CX}" cy="${CY}" r="88" fill="#191919"/><text x="${CX}" y="${CY - 4}" text-anchor="middle" font-size="40" font-weight="800" fill="#fff">당신</text><text x="${CX}" y="${CY + 30}" text-anchor="middle" font-size="19" fill="#d5d5d5">하나를 골라 시작</text>`;

// 진영 이름표
const tag = (x, y, t, anchor = 'middle') => `<text x="${x}" y="${y}" text-anchor="${anchor}" font-size="25" font-weight="800" fill="#191919" letter-spacing="1">${t}</text>`;
let tags = '';
tags += `<path d="M30,200 H590" stroke="#191919" stroke-width="3"/>` + tag(34, 188, '아스카론 제국 9', 'start');
tags += `<path d="M610,200 H1170" stroke="#191919" stroke-width="3"/>` + tag(1166, 188, '아크디아 연합 8', 'end');
tags += `<path d="M30,${B + 150} H1170" stroke="#191919" stroke-width="3"/>` + tag(600, B + 184, '오르비스 자유연방 11');
const cutL = (sideY[5] + sideY[6]) / 2, cutR = (sideY[4] + sideY[5]) / 2;
tags += `<path d="M20,${cutL} H310" stroke="#191919" stroke-width="2" stroke-dasharray="3 6"/><path d="M890,${cutR} H1180" stroke="#191919" stroke-width="2" stroke-dasharray="3 6"/>`;
tags += `<text x="24" y="${cutL - 10}" font-size="18" font-weight="700" fill="#555">제국 ↑</text><text x="24" y="${cutL + 24}" font-size="18" font-weight="700" fill="#555">오르비스 ↓</text>`;
tags += `<text x="1176" y="${cutR - 10}" text-anchor="end" font-size="18" font-weight="700" fill="#555">↑ 연합</text><text x="1176" y="${cutR + 24}" text-anchor="end" font-size="18" font-weight="700" fill="#555">↓ 오르비스</text>`;

// 범례 + 사건표
let leg = '';
const ly = B + 232;
leg += `<line x1="40" y1="${ly}" x2="100" y2="${ly}" stroke="#257de0" stroke-width="10" stroke-linecap="round"/><text x="112" y="${ly + 8}" font-size="22" fill="#191919">굵은 줄 = 첫 물음을 던지는 인물</text>`;
leg += `<line x1="470" y1="${ly}" x2="530" y2="${ly}" stroke="#257de0" stroke-width="3.5" stroke-linecap="round"/><text x="542" y="${ly + 8}" font-size="22" fill="#191919">가는 줄 = 첫 막에 나옴</text>`;
leg += `<circle cx="800" cy="${ly}" r="17" fill="#257de0"/><text x="800" y="${ly + 7}" text-anchor="middle" font-size="19" font-weight="800" fill="#191919">황</text><text x="826" y="${ly + 8}" font-size="22" fill="#191919">색 점 = 목소리·명령서로만 나옴</text>`;
const ly2 = ly + 48;
leg += `<circle cx="58" cy="${ly2}" r="15" fill="none" stroke="#8a8a8a" stroke-width="4" stroke-dasharray="6 6"/><text x="84" y="${ly2 + 8}" font-size="22" fill="#191919">점선 고리 = 어느 첫 막에도 없음 (${late.length}명)</text>`;
leg += `<circle cx="560" cy="${ly2}" r="15" fill="#191919"/><text x="560" y="${ly2 + 7}" text-anchor="middle" font-size="19" fill="#fff">★</text><text x="584" y="${ly2 + 8}" font-size="22" fill="#191919">히로인 5</text>`;
leg += `<circle cx="730" cy="${ly2}" r="15" fill="#fff" stroke="#191919" stroke-width="2.5"/><text x="730" y="${ly2 + 7}" text-anchor="middle" font-size="17" font-weight="700" fill="#191919">½</text><text x="754" y="${ly2 + 8}" font-size="22" fill="#191919">키워드북 한 칸을 둘이 나눠 씀 (16명)</text>`;
const ly3 = ly2 + 54;
leg += `<text x="40" y="${ly3}" font-size="22" font-weight="700" fill="#191919">사건표 — 이름 옆 번호가 그 인물이 걸린 사건 (괄호 = 걸린 칸 수)</text>`;
EVENTS.forEach((e, i) => {
  const col = i % 4, row = Math.floor(i / 4);
  leg += `<text x="${40 + col * 285}" y="${ly3 + 38 + row * 34}" font-size="21" fill="#191919"><tspan font-weight="700">${CIRC[i]}</tspan> ${esc(e)} <tspan fill="#555">(${evCount[i]})</tspan></text>`;
});


// 이 그림에서 보이는 것 (직접 계산해 확인한 것만 적는다)
const SEEN = [
  '다섯 시작 설정 모두, 첫 물음을 던지는 인물의 키워드북 칸이 첫 턴에 열린다.',
  '28인 가운데 22명은 어느 첫 막에든 걸려 있다. 6명(황제·바론·길버트·크루제·뱌쿠야·세키)은 사건이 불러야 나온다.',
  '사건 ⑤ 안개 속의 공조와 ⑧ 끝을 고르는 날은 걸린 칸이 둘씩뿐이다.',
  '16명은 400자 칸 하나를 둘이 나눠 쓴다. 한 사람 몫이 200자 안팎이다.',
];
const ly4 = ly3 + 38 + 34 + 46;
leg += `<rect x="30" y="${ly4}" width="1140" height="${44 + SEEN.length * 36}" rx="16" fill="#f4f4f4"/>`;
leg += `<text x="52" y="${ly4 + 36}" font-size="22" font-weight="800" fill="#191919">이 그림에서 보이는 것</text>`;
SEEN.forEach((t, i) => { leg += `<text x="52" y="${ly4 + 72 + i * 36}" font-size="21" fill="#191919">· ${esc(t)}</text>`; });

const html = `<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
${FONT ? `@font-face{font-family:"Pretendard";src:url("file://${FONT}") format("woff2");font-weight:100 900;}` : ''}
html,body{margin:0;background:#fff}
svg{display:block;font-family:"Pretendard","Noto Sans CJK KR","Noto Sans KR",sans-serif}
</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
<defs>${defs}</defs>
<rect width="${W}" height="${H}" fill="#fff"/>
<text x="40" y="78" font-size="50" font-weight="800" fill="#191919">작동 거미줄</text>
<text x="40" y="124" font-size="25" fill="#555">에테르 크로니클 — 다섯 시작 설정이 28인 가운데 누구에게 닿는가 (크랙 칸 초안 12/09 기준)</text>
${tags}${edges}${nodes}${leg}
</svg></body></html>`;

(async () => {
  const out = path.join(HERE, '..', '작동_거미줄.png');
  fs.writeFileSync(path.join(HERE, '작동_거미줄.html'), html);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
  await p.setContent(html, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  await p.screenshot({ path: out, fullPage: true });
  await b.close();
  console.log('ok', out, 'late=', late.join(','), 'events=', evCount.join(','));
})();
