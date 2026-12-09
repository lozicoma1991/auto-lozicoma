// 관계도 자리 잡기: graph.json → data.js
// 쓰는 법: node build.cjs   (Node만 있으면 됨, 따로 받을 것 없음)
// 마인드맵(가운데 → 세 나라 → 묶음 → 사람)과 거미줄(사람 사이 관계망)의 좌표를 계산해 data.js에 쓴다.
const fs = require('fs');
const path = require('path');
const DIR = __dirname;
const G = JSON.parse(fs.readFileSync(path.join(DIR, 'graph.json'), 'utf8'));

// ───────── 고정값
const S = 2600, C = S / 2;                 // 그림 한 변, 가운데
const FAC_ORDER = ['제국', '연합', '오르비스'];
const GAP = 9;                              // 나라 사이 빈 각(도)
// 그림용 묶음(설정 아님: 직함으로 나눈 보기 편의)
const GROUPS = {
  제국: [['황실', ['아우렐리우스', '코넬리아', '유페미아']], ['황정', ['슈나이젤', '아글라이아', '제리에']], ['군부', ['아이젠', '세베루스']], ['파문', ['바론']]],
  연합: [['의회', ['길버트', '리본즈']], ['마도과학원', ['헤르타']], ['전략병기 부대', ['타츠야', '미유키']], ['함대', ['우르키오라', '렌', '크루제']]],
  오르비스: [['석판 일곱 자리', ['다이카쿠', '아서', '가웨인', '레오니다스', '뱌쿠야', '세키', '프론탈']], ['자리 없음', ['시즈카', '랜슬롯', '히자쿠라', '엘멜로이 2세']]],
};

let seed = 20261209;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const rad = d => (d * Math.PI) / 180;
const pol = (r, a) => [C + r * Math.cos(rad(a)), C + r * Math.sin(rad(a))];

const people = G.nodes.filter(n => n.no > 0);
const user = G.nodes.find(n => n.no === 0);
const byName = Object.fromEntries(G.nodes.map(n => [n.name, n]));
for (const f of FAC_ORDER) {
  const listed = GROUPS[f].flatMap(g => g[1]);
  const actual = people.filter(n => n.faction === f).map(n => n.name);
  const miss = actual.filter(x => !listed.includes(x)), extra = listed.filter(x => !actual.includes(x));
  if (miss.length || extra.length) throw new Error(`${f} 묶음 불일치: 빠짐 ${miss} / 없는 이름 ${extra}`);
}
const edges = G.edges.filter(e => byName[e.a] && byName[e.b] && e.a !== e.b);
if (edges.length !== G.edges.length) console.warn('이름이 안 맞아 뺀 줄', G.edges.length - edges.length);

// ───────── 나라별 각도 구간 (위에서 시계 방향: 제국 → 연합 → 오르비스)
const total = people.length, per = (360 - GAP * 3) / total;
const sector = {};
let a0 = -90 - (people.filter(n => n.faction === '제국').length * per) / 2 - 20;
for (const f of FAC_ORDER) {
  const k = people.filter(n => n.faction === f).length;
  sector[f] = { start: a0, span: k * per, k };
  a0 += k * per + GAP;
}

// ───────── 마인드맵: 묶음 순서대로 바깥 고리에, 묶음 마디는 그 평균 각에
const mind = { nodes: {}, groups: [], hubs: {} };
const R_HUB = 340, R_GRP = 600, R_LEAF = 860;
for (const f of FAC_ORDER) {
  const s = sector[f];
  let i = 0;
  const hubAng = s.start + s.span / 2;
  mind.hubs[f] = { ang: hubAng, xy: pol(R_HUB, hubAng) };
  for (const [gname, list] of GROUPS[f]) {
    const angs = list.map(() => s.start + (i++ + 0.5) * per);
    list.forEach((n, j) => (mind.nodes[n] = { ang: angs[j], xy: pol(R_LEAF, angs[j]) }));
    const ga = angs.reduce((x, y) => x + y, 0) / angs.length;
    mind.groups.push({ faction: f, name: gname, ang: ga, xy: pol(R_GRP, ga), members: list });
  }
}

// ───────── 거미줄: 나라 구간 안에서 순서와 안·바깥 고리를 담금질로 고른다
const RINGS = [690, 1030];
const fac = FAC_ORDER.map(f => people.filter(n => n.faction === f).map(n => n.name));
const st = { order: fac.map(l => l.slice()), ring: Object.fromEntries(people.map((n, i) => [n.name, i % 2])) };
function place(state) {
  const P = { [user.name]: [C, C] };
  FAC_ORDER.forEach((f, fi) => {
    const s = sector[f];
    state.order[fi].forEach((n, i) => {
      const ang = s.start + (i + 0.5) * per;
      P[n] = pol(RINGS[state.ring[n]], ang);
    });
  });
  return P;
}
const segX = (p, q, r, s) => {
  const d = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  return d(p, q, r) * d(p, q, s) < 0 && d(r, s, p) * d(r, s, q) < 0;
};
const distSeg = (p, a, b) => {
  const vx = b[0] - a[0], vy = b[1] - a[1], L = vx * vx + vy * vy;
  let t = L ? ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L : 0;
  t = Math.max(0, Math.min(1, t));
  return Math.hypot(p[0] - a[0] - t * vx, p[1] - a[1] - t * vy);
};
const pairs = [...new Map(edges.map(e => [[e.a, e.b].sort().join('|'), [e.a, e.b]])).values()];
function cost(state) {
  const P = place(state);
  let c = 0;
  const seg = pairs.map(([a, b]) => [P[a], P[b], a, b]);
  const ns = Object.keys(P);
  for (let i = 0; i < ns.length; i++) for (let j = i + 1; j < ns.length; j++) {
    const d = Math.hypot(P[ns[i]][0] - P[ns[j]][0], P[ns[i]][1] - P[ns[j]][1]);
    if (d < 210) c += (210 - d) * 6;                      // 얼굴과 이름표가 겹침
  }
  for (let i = 0; i < seg.length; i++) {
    c += Math.hypot(seg[i][0][0] - seg[i][1][0], seg[i][0][1] - seg[i][1][1]) * 0.006;
    for (let j = i + 1; j < seg.length; j++) {
      const [p, q, a, b] = seg[i], [r, s, x, y] = seg[j];
      if (a === x || a === y || b === x || b === y) continue;
      if (segX(p, q, r, s)) c += 6;
    }
    for (const n of Object.keys(P)) {
      if (n === seg[i][2] || n === seg[i][3]) continue;
      if (distSeg(P[n], seg[i][0], seg[i][1]) < 60) c += 25;   // 줄이 남의 얼굴을 지나감
    }
  }
  return c;
}
let cur = cost(st), best = JSON.parse(JSON.stringify(st)), bestC = cur;
const ITER = 30000;
for (let it = 0; it < ITER; it++) {
  const T = 40 * (1 - it / ITER) + 0.05;
  const cand = { order: st.order.map(l => l.slice()), ring: { ...st.ring } };
  const fi = Math.floor(rnd() * 3);
  if (rnd() < 0.3) { const n = cand.order[fi][Math.floor(rnd() * cand.order[fi].length)]; cand.ring[n] ^= 1; }
  else {
    const l = cand.order[fi], i = Math.floor(rnd() * l.length), j = Math.floor(rnd() * l.length);
    [l[i], l[j]] = [l[j], l[i]];
  }
  const cc = cost(cand);
  if (cc < cur || rnd() < Math.exp((cur - cc) / T)) {
    st.order = cand.order; st.ring = cand.ring; cur = cc;
    if (cc < bestC) { bestC = cc; best = JSON.parse(JSON.stringify(cand)); }
  }
}
const WP = place(best);
console.log('거미줄 비용', Math.round(bestC));

// ───────── 거미줄 줄 모양(가운데로 조금 휘는 곡선)과 이름표 자리
const NODE_R = 44;
function ctrl(p, q) {
  const m = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
  const k = 0.22;
  return [m[0] + (C - m[0]) * k, m[1] + (C - m[1]) * k];
}
const bez = (p, c, q, t) => [
  (1 - t) ** 2 * p[0] + 2 * (1 - t) * t * c[0] + t * t * q[0],
  (1 - t) ** 2 * p[1] + 2 * (1 - t) * t * c[1] + t * t * q[1],
];
// 같은 두 사람 사이 줄이 둘 이상이면(공적·사적) 서로 반대로 조금 벌린다
const multi = {};
for (const e of edges) { const k = [e.a, e.b].sort().join('|'); (multi[k] = multi[k] || []).push(e); }
const boxes = [];
for (const n of Object.keys(WP)) {
  const [x, y] = WP[n];
  boxes.push([x - 82, y - NODE_R - 8, x + 82, y + NODE_R + 64]); // 얼굴 + 이름·직함 두 줄
}
const over = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
const labW = s => [...s].length * 14.2 + 16;
const webEdges = [];
const sorted = edges.map((e, i) => ({ e, i })).sort((x, y) => {
  const L = o => Math.hypot(WP[o.e.a][0] - WP[o.e.b][0], WP[o.e.a][1] - WP[o.e.b][1]);
  return L(x) - L(y);
});
for (const { e, i: idx } of sorted) {
  const p = WP[e.a], q = WP[e.b];
  let c = e.a === user.name || e.b === user.name ? [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2] : ctrl(p, q);
  const k = [e.a, e.b].sort().join('|');
  const sib = multi[k];
  if (sib.length > 1) {
    const si = sib.indexOf(e), off = (si - (sib.length - 1) / 2) * 70;
    const dx = q[0] - p[0], dy = q[1] - p[1], L = Math.hypot(dx, dy) || 1;
    c = [c[0] - (dy / L) * off, c[1] + (dx / L) * off];
  }
  const w = labW(e.label), h = 26;
  let bestT = 0.5, bestS = Infinity, bestB = null;
  for (const t of [0.5, 0.45, 0.55, 0.4, 0.6, 0.35, 0.65, 0.3, 0.7, 0.25, 0.75, 0.2, 0.8]) {
    const [x, y] = bez(p, c, q, t);
    const b = [x - w / 2, y - h / 2, x + w / 2, y + h / 2];
    let s = Math.abs(t - 0.5) * 30;
    for (const o of boxes) s += over(b, o) * 10;
    if (b[0] < 8 || b[2] > S - 8 || b[1] < 8 || b[3] > S - 8) s += 1e6;
    if (s < bestS) { bestS = s; bestT = t; bestB = b; }
  }
  boxes.push(bestB);
  const [lx, ly] = bez(p, c, q, bestT);
  webEdges.push({ ...e, idx, c, lx, ly, lw: w });
}

// ───────── data.js
const out = {
  size: S,
  nodes: G.nodes.map(n => ({
    ...n,
    mind: n.no ? mind.nodes[n.name] : null,
    web: WP[n.name],
  })),
  groups: mind.groups,
  hubs: mind.hubs,
  sector,
  edges: webEdges.sort((x, y) => x.idx - y.idx),
  rings: { mind: [R_HUB, R_GRP, R_LEAF], web: RINGS },
};
fs.writeFileSync(path.join(DIR, 'data.js'), '// build.cjs가 만든 파일. 손으로 고치지 말고 graph.json을 고친 뒤 node build.cjs\nwindow.REL = ' + JSON.stringify(out) + ';\n');
console.log('사람', people.length, '줄', webEdges.length, '묶음', mind.groups.length);
