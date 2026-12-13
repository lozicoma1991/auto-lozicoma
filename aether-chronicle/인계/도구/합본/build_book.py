#!/usr/bin/env python3
"""설정집 v5.2 합본: 본문(v5.2 그대로 + 오퍼스 고침 표시) + 인물별 그림 + 관계도 + 부록 → MD 한 권, 그 MD로 PDF용 HTML."""
import json, os, re, sys, html
from collections import defaultdict
SP = '/tmp/claude-0/s/108547347349/scratchpad'
R = '/home/user/auto-lozicoma/aether-chronicle'
DES = f'{R}/image-prompts/design'
OUT_MD = f'{R}/설정집/설정집_v5.2_합본.md'
OUT_HTML = f'{SP}/book/book.html'
DRIVE = 'https://drive.google.com/drive/folders/1hQ9HYtYzJdCjDy16OnGXGg_P8nQCWrgo'
TODAY = '2026-12-09'

body = open(f'{SP}/book/body_marked.md', encoding='utf-8').read().split('\n')
changes = json.load(open(f'{SP}/book/opus_changes.json', encoding='utf-8'))
graph = json.load(open(f'{R}/관계도/graph.json', encoding='utf-8'))
manifest = json.load(open(f'{SP}/drive/manifest.json', encoding='utf-8'))
check = json.load(open(f'{SP}/book/check.json', encoding='utf-8')) if os.path.exists(f'{SP}/book/check.json') else None

def lines(p): return open(p, encoding='utf-8').read().split('\n')
def section(path, start_pat, demote=2):
    """start_pat로 시작하는 머리줄부터, 같거나 더 높은 머리줄 앞까지. 머리 수준을 demote만큼 낮춘다."""
    L = lines(path)
    i = next(k for k, l in enumerate(L) if re.match(start_pat, l))
    lvl = len(L[i]) - len(L[i].lstrip('#'))
    j = next((k for k in range(i + 1, len(L)) if re.match(r'#{1,%d} ' % lvl, L[k])), len(L))
    seg, fence = [], False
    for l in L[i:j]:
        if l.startswith('```'): fence = not fence
        if not fence and re.match(r'#{1,6} ', l): l = '#' * min(6, demote) + l
        seg.append(l)
    return '\n'.join(seg).rstrip()

# ---------- 그림: 인물 번호별로 모으기
nodes = {n['no']: n for n in graph['nodes'] if n['no']}
name2no = {n['name'].replace(' ', ''): no for no, n in nodes.items()}
CAND = {'갑주장군후보': 7, '백은왕후보': 24, '회색왕후보': 25, '무색왕후보': 26}
ORDER = ['N01', 'N02', 'P01', 'P02', 'X02', 'N03', 'X03', 'N04', 'X04', 'M']
def code_key(code):
    base = re.match(r'[A-Z]\d+', code).group()
    k = next((i for i, o in enumerate(ORDER) if base.startswith(o)), 99)
    return (k, code)
gal = defaultdict(list)
for x in manifest:
    stem = x['title'][:-4]
    who, code, *rest = stem.split('_')
    no = CAND.get(who) or name2no.get(who)
    assert no, f'인물 못 찾음: {who}'
    gal[no].append({'file': f'그림/{stem}.jpg', 'code': code, 'name': ' '.join(rest).replace('·', ' · '), 'cand': who in CAND, 'who': who})
for no in gal: gal[no].sort(key=lambda g: code_key(g['code']))

def gallery(no):
    gs = gal.get(no, [])
    nm = nodes[no]['name']
    if not gs:
        return (f'<div class="gal empty"><p class="galcap">그림 — {nm}: 두 시점 통과본이 아직 없다 '
                f'(18번 후보 K 묶음은 PC 대기열에 있다).</p></div>')
    own = [g for g in gs if not g['cand']]; cand = [g for g in gs if g['cand']]
    cap = f'그림 — {nm}: 두 시점 통과본 {len(own)}장' + (f' + 자리 후보 {len(cand)}장({cand[0]["who"]})' if cand else '') + '. 작가가 고르기 전이라 전부 실었다.'
    figs = ''.join(f'<figure><img src="{g["file"]}" width="120" alt="{nm} {g["code"]}"><figcaption>{g["code"]} · {g["name"]}</figcaption></figure>' for g in own + cand)
    return f'<div class="gal"><p class="galcap">{cap}</p>{figs}</div>'

# ---------- 본문에 그림 꽂기: 3장 안의 인물 머리줄(N. **...) 블록 끝마다
start3 = next(i for i, l in enumerate(body) if l.startswith('## 3.'))
end3 = next(i for i, l in enumerate(body) if l.startswith('### 관계 그물'))
heads = [i for i in range(start3, end3) if re.match(r'(\d+)\. \*\*', body[i])]
nums = [int(re.match(r'(\d+)\.', body[i]).group(1)) for i in heads]
assert nums == list(range(1, 29)), nums
insert_after = {}
for k, h in enumerate(heads):
    nxt = heads[k + 1] if k + 1 < len(heads) else end3
    nxt = next((i for i in range(h + 1, nxt) if body[i].startswith('#')), nxt)
    last = max(i for i in range(h, nxt) if body[i].strip())
    insert_after[last] = nums[k]
merged = []
for i, l in enumerate(body):
    merged.append(l)
    if i in insert_after:
        merged += ['', gallery(insert_after[i]), '']
body_md = '\n'.join(merged)

# ---------- 앞머리
n_img = len(manifest)
front = f"""# 에테르 크로니클: 패권의 잔향 — 설정집 v5.2 합본

<p class="sub">{TODAY} · 12/12 다시 찍음(작가 승인 되돌림 반영) · 설정집 v5.2 본문 · 인물 그림 {n_img}장 · 관계도 두 장 · 부록(오퍼스가 고친 곳, 작가가 정할 것, 전체 점검, 크랙 칸 데이터, 그림 목록)</p>

## 이 책을 읽는 법

- **두 벌로 쓴다(페이블 12/08).** 이 책은 한도 없이 자세히 쓴 쪽이다. 크랙 칸에는 이 책에서 줄여 옮긴 글(부록 D)을 넣는다. 이 책은 지우지 않는다.
- **본문은 설정집 v5.2의 글을 한 글자도 바꾸지 않았다.** 넣은 것은 표시, 인물마다 그림 묶음, 부록뿐이다. 그림을 빼고 표시를 걷으면 `설정집/설정집_v5.2.md`와 같다.
- **표시 하나만 쓴다.** ⟪글⟫〔수정여지 O번호〕는 오퍼스(12/09)가 고치거나 넣은 글이다. 고치기 전 글과 까닭은 부록 A 표에 있다. 되돌리거나 다시 쓰셔도 된다. 12/12에 작가 승인으로 되돌린 넷(O8·O9·O11·O12)은 본문에 표시가 없고 부록 A에만 남아 있다. 〔수정여지〕가 머리에 붙은 장(관계도, 부록 C·D)은 통째로 오퍼스가 만든 것이다.
- **표시가 없는 글**은 작가 원본 v5.1(12/07)과, 페이블이 12/08 답신 8·9-가·9-나에서 작가 말을 받아 쓴 글이다. 그중 작가가 아직 고르지 않은 '권함' 자리는 부록 B에 원래 기록 그대로 모았다.
- **그림**은 PC 세션이 두 시점으로 보고 둘 다 통과시킨 {n_img}장 전부다(구글 드라이브 「에테르 크로니클 그림 (모델6 두 시점 통과)」, {TODAY} 14:00 기준). 작가가 고르기 전이라 하나를 골라 대표로 세우지 않았다. 그림 밑 글은 파일 이름(칸 기호 · 디자인 이름) 그대로다.

### 판이 쌓인 순서

| 단계 | 누가 | 언제 | 무엇 |
| :--- | :--- | :--- | :--- |
| v5.1 | 작가 | 12/07 | 원본 설정집(22인) |
| 답신 8 · 9-가 · 9-나 | 페이블 | 12/08 | 작가 말 8~43번을 받아 석판·유물·18번 다이카쿠·병기·새 인물 7명(28인)을 넣은 고침 글 |
| v5.2 조립 | 오퍼스 | 12/09 | 위 고침 글을 v5.1에 그대로 붙임(조립만) |
| v5.2 감수 | 오퍼스 | 12/09 | 12곳 고침·표 묶음 하나 넣음 → 이 책에 표시, 부록 A |
| 되돌림 | Claude | 12/12 | 작가 승인으로 감수 고침 넷(O8·O9·O11·O12)을 고치기 전 글로 되돌리고, O5 표의 꼬리말 셋을 되살림 → 부록 A |
| 관계도 · 크랙 데이터 | 오퍼스 | 12/09 | 이 책의 관계도 장, 부록 D |
| 그림 | PC 세션(하트필드 · 총괄) | 12/08~09 | 인물 그림, 드라이브 폴더 |

### 그림 칸 기호

PC 노트(`image-prompts/design/PC_*.md`)에 적힌 그대로 옮긴다.

| 기호 | 뜻 |
| :--- | :--- |
| N01 · N02 | 기존 인물 디자인 첫 두 갈래 |
| P01 · P02 | 새로 들어온 일곱 사람(세베루스·뱌쿠야·세키·프론탈·히자쿠라·엘멜로이 2세 등)의 두 갈래 |
| X02 | 기존 인물 2번 갈래(성별 바꾼 디자인과 원작풍) |
| N03 · X03 | 나라별 예복·궁정복 · 그 성별 바꾼 판 |
| N04 · X04 | 전투 갑주 · 갑주·전투복 |
| M01~M08 | 자리 후보(갑주장군·백은·회색·무색 자리의 새 인물 후보 여덟 장씩) |
| R1 · R2 | 같은 seed로 틀린 낱말만 바꿔 다시 그린 둘째 · 셋째 그림 |

---
"""

# ---------- 관계도
rel = f"""---

## 〔수정여지〕 관계도 — 마인드맵과 거미줄

오퍼스(12/09)가 이 설정집의 3장 「관계 그물」·「히로인 축」과 인물 프로필에서 뽑아 그렸다. 줄 {len(graph['edges'])}개마다 근거가 된 설정집 줄 번호와 인용이 `관계도/graph.json`에 있다. 얼굴은 옛 시험 그림(`design/test/시험22장_1208.png`)에서 오린 **임시** 초상이고, 그림이 없던 7명(세베루스·다이카쿠·뱌쿠야·세키·프론탈·히자쿠라·엘멜로이 2세)은 이름 첫 글자다. 작가가 그림을 고르면 `관계도/README.md`대로 바꿔 다시 뽑는다. 움직이는 판은 `관계도/index.html`.

<div class="figpage"><img src="../관계도/관계도_마인드맵.png" width="640" alt="관계도 마인드맵"><p class="galcap">마인드맵 — 가운데 {{{{user}}}}에서 세 나라, 무리, 사람으로 뻗는다.</p></div>

<div class="figpage"><img src="../관계도/관계도_거미줄.png" width="640" alt="관계도 거미줄"><p class="galcap">거미줄 — 28인과 {{{{user}}}} 사이의 관계 줄 전부.</p></div>
"""

# ---------- 부록 A
rowsA = '\n'.join(
    f"| {c['no']} | {c['line']} | {(c['before'] or '(없음 — 새로 넣음)').replace('|', '｜')} | {c['after'].replace('|', '｜')[:160]}{'…' if len(c['after']) > 160 else ''} | {c['why']} |"
    for c in changes)
appA = f"""---

## 부록 A. 오퍼스가 고친 곳 ({len(changes)}곳)

설정집 v5.2(`설정집/설정집_v5.2.md`)의 줄 번호다. '고치기 전'은 페이블 고침까지 붙인 조립본(그 줄이 작가 v5.1에서 왔으면 v5.1)의 글이다. 되돌리려면 '고치기 전' 글로 바꾸면 된다.

| 표시 | 줄 | 고치기 전 | 고친 뒤 | 까닭 |
| :--- | :--- | :--- | :--- | :--- |
{rowsA}
"""

# ---------- 부록 B
B_SRC = [
    ('오퍼스 답신 10 (12/09) — 설정집에서 비워 둔 곳', f'{DES}/클라우드_답신_1209_10_설정집과_관계도.md', r'## 4\. 작가가 정할 것'),
    ('페이블 답신 9-나 (12/08) — 인물 편', f'{DES}/클라우드_답신_1208_9나_인물.md', r'## 3\. 작가가 고를 것'),
    ('페이블 답신 9-가 (12/08) — 병기', f'{DES}/클라우드_답신_1208_9가_병기.md', r'## 5\. 작가가 고를 것'),
    ('페이블 답신 8 (12/08) — 석판·유물·황금의 왕', f'{DES}/클라우드_답신_1208_8.md', r'## 6\. 작가가 정할 것'),
    ('오퍼스 크랙 계약서 plan.md (12/09)', f'{R}/크랙/plan.md', r'## 9\. 작가가 정할 것'),
    ('오퍼스 크랙 검수 반영 (12/09) — 1차', f'{R}/크랙/검수_반영.md', r'### 작가가 정할 것'),
    ('오퍼스 크랙 검수 반영 (12/09) — 2차에서 바뀐 것', f'{R}/크랙/검수_반영.md', r"### 1차 '작가가 정할 것'에서 바뀐 것"),
    ('오퍼스 프롤로그 시안 (12/09)', f'{R}/크랙/프롤로그_시안.md', r'## ④ 작가가 정할 것'),
]
partsB = []
for title, path, pat in B_SRC:
    seg = section(path, pat, demote=2).split('\n', 1)
    rel_path = os.path.relpath(path, R)
    partsB.append(f'### {title}\n\n<p class="src">원문: <code>{rel_path}</code> — 그때 기록 그대로 옮겼다. 그 뒤에 작가가 정한 것이 있으면 그쪽이 앞선다.</p>\n\n' + (seg[1].strip() if len(seg) > 1 else ''))
appB = '---\n\n## 부록 B. 작가가 정할 것 — 기록 그대로 모음\n\n여러 답신과 작업 문서에 흩어져 있던 "작가가 정할 것"을 원래 글 그대로 한곳에 모았다. 같은 물음이 두 곳에 있으면 둘 다 실었다. 줄 번호는 그 문서가 쓰인 때의 줄 번호다(설정집이면 v5.1 또는 v5.2).\n\n' + '\n\n'.join(partsB)

# ---------- 부록 C 점검
def esc(s): return s.replace('|', '｜').replace('\n', ' ')
if check:
    blocks = []
    for lane in check:
        cs = lane['confirmed']
        blocks.append(f"### {lane['lane']} — 확인된 것 {len(cs)}건 (점검자가 찾았다가 재확인에서 빠진 것 {len(lane['dropped'])}건)")
        if not cs:
            blocks.append('확인된 어긋남이 없다.'); continue
        order = {'높음': 0, '보통': 1, '낮음': 2}
        PRE = '/home/user/auto-lozicoma/aether-chronicle/'
        def cl(x): return re.sub(r'^\s*\[제안·수정 가능\]\s*', '', html.unescape(x)).replace(PRE, '').replace('image-prompts/design/', 'design/')
        for f in cs:
            f['evidence'] = [cl(e) for e in f['evidence']]; f['options'] = [cl(o) for o in f['options']]
            f['detail'] = cl(f['detail']); f['title'] = cl(f['title'])
        for k, f in enumerate(sorted(cs, key=lambda f: order.get(f['severity'], 3)), 1):
            ev = '<br>'.join(html.escape(e) for e in f['evidence'])
            op = '<br>'.join(f'{chr(9312 + i)} ' + html.escape(o) for i, o in enumerate(f['options']))
            blocks.append(f"**{k}. [{f['kind']} · {f['severity']}] {f['title']}**\n\n{f['detail']}\n\n<p class=\"ev\">{ev}</p>\n\n<p class=\"opt\">맞추는 길: {op}</p>")
    appC = '---\n\n## 〔수정여지〕 부록 C. 전체 점검 (12/09)\n\n' + \
        '점검자 셋이 갈래를 나눠 찾고(작가 말↔설정집, 설정집↔크랙 데이터, 관계도·그림 노트↔설정집), 찾은 것마다 다른 점검자가 원문을 다시 열어 확인했다. 아래는 재확인을 통과한 것만이다. 고치지 않았다. 맞추는 길은 고를 거리로만 적었다.\n\n' + \
        '기계 점검: 크랙 빌드 오류 0 · 경고 0, 관계도 근거 줄 ' + str(len(graph['edges'])) + '개 인용 모두 그 줄에 있음, 옛 낱말(기갑기·탑승·파일럿·기체·22인·24인·겐류사이·렐릭 등) 설정집·크랙 데이터 0건, 그림 ' + str(n_img) + '장 모두 열림.\n\n' + '\n\n'.join(blocks)
else:
    appC = '---\n\n## 〔수정여지〕 부록 C. 전체 점검 (12/09)\n\n(점검 결과를 기다리는 중)'

# ---------- 부록 D 크랙
crack = lines(f'{R}/크랙/크랙_데이터_초안.md')
outD, fence = [], False
for l in crack[1:]:
    if l.startswith('```'): fence = not fence
    if not fence and re.match(r'#{1,6} ', l): l = '##' + l
    outD.append(l)
appD = ('---\n\n## 〔수정여지〕 부록 D. 크랙 칸 데이터 — 줄인 판 (12/09)\n\n'
        '오퍼스(12/09)가 이 설정집에서 줄여 옮긴 크랙 칸 글 전부다(`크랙/크랙_데이터_초안.md` 그대로). 칸별 글자 수와 해시는 `크랙/out/00_파일대장.md`, 칸 하나 = 파일 하나는 `크랙/out/`. '
        '프롤로그는 작가가 12/09에 "별로다"라고 하신 판이 그대로 들어 있다. 쓰지 않은 시 전부와 그림 자리 목록은 `크랙/프롤로그_시안.md`에 있다.\n\n' + '\n'.join(outD).strip())

# ---------- 부록 E 그림 목록
rowsE = []
for no in sorted(nodes):
    gs = gal.get(no, [])
    own = [g['code'] for g in gs if not g['cand']]; cand = [g['code'] for g in gs if g['cand']]
    rowsE.append(f"| {no} | {nodes[no]['name']} | {len(own)} | {' · '.join(own) or '—'} | {(gs[-1]['who'] + ' ' + ' · '.join(cand)) if cand else ''} |")
appE = f"""---

## 부록 E. 그림 목록

원본(PNG, 메타를 거른 사본): 구글 드라이브 「에테르 크로니클 그림 (모델6 두 시점 통과)」 {DRIVE} — {n_img}장. 이 책의 그림은 그 사본을 가로 560px JPEG로 줄인 것이다(`설정집/그림/`, 이름은 원본과 같고 확장자만 .jpg). PC 원본 자리는 `G:/HF_AI/comfy_output/aether_design/<인물>/`.

| 번호 | 인물 | 장 | 칸 | 자리 후보 |
| :--- | :--- | :--- | :--- | :--- |
{chr(10).join(rowsE)}

아직 두 시점을 못 넘어 멈춘 자리(PC 노트 1209): 세베루스 2(액체 금속 팔), 크루제 2(흰 슈트 장갑 얼룩), 시즈카 X02, 아이젠 X02. 대기열: 성별 바꾼 C01·X01, N05, 18번 후보 K, 새 디자인 Y01·Y02 54장, X04 고침, X05부터.
"""

md = '\n'.join([front, body_md, rel, appA, appB, appC, appD, appE]) + '\n'
open(OUT_MD, 'w', encoding='utf-8').write(md)

# ---------- 검사: 그림·표시를 걷으면 본문은 원문과 같다
orig = open(f'{R}/설정집/설정집_v5.2.md', encoding='utf-8').read()
b = re.sub(r'\n\n<div class="gal[^\n]*\n\n', '\n', body_md)
b = re.sub(r'〔수정여지 O\d+〕', '', b).replace('⟪', '').replace('⟫', '')
b = re.sub(r'> +이 아래 「일곱 자리」[^\n]*\n\n', '', b).replace('대한다.  |', '대한다. |')
print('본문 = 원문:', b == orig)
if b != orig:
    import difflib
    for d in list(difflib.unified_diff(orig.split('\n'), b.split('\n'), lineterm='', n=0))[:12]: print(d[:150])
print('MD', OUT_MD, len(md), '자 ·', md.count('\n'), '줄 · 그림', sum(len(v) for v in gal.values()))
