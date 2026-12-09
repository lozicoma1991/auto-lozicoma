# 에테르 크로니클 크랙 칸 빌드: data.json → out/*.txt + 00_파일대장.md + 크랙_데이터_초안.md
# 쓰는 법: python3 build.py [data.json]   (오류가 0이어야 송부)
import hashlib, json, re, sys, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'data.json')
D = json.load(open(SRC, encoding='utf-8'))
OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)

PEOPLE = ['아우렐리우스', '슈나이젤', '아이젠', '제리에', '코넬리아', '유페미아', '세베루스', '아글라이아', '바론',
          '길버트', '리본즈', '헤르타', '타츠야', '미유키', '우르키오라', '렌', '크루제',
          '다이카쿠', '시즈카', '아서', '가웨인', '랜슬롯', '레오니다스', '뱌쿠야', '세키', '프론탈', '히자쿠라', '엘멜로이']
# 시작 상황 명부는 낱말 속에 묻히지 않게 긴 이름으로 찾는다
ROSTER = [{'렌': '렌 아스카', '엘멜로이': '엘멜로이 2세'}.get(p, p) for p in PEOPLE]
# 원형(모티브) 쪽 이름 목록(참고용)
ORIGIN_LIST = ['길가메쉬', '브리타니아', '소스케', '듀랜달', '알마크', '시바 ', '쉬퍼', '바지룰', '나탈', '신 아스카', '라우 르', '르 크루제',
          '고쿠조지', '우즈미', '아스하', '우노하나', '레츠', '아르토리아', '펜드래건', '쿠루루기', '스자쿠', '이스칸달', '쿠치키',
          '에미야', '키리츠구', '풀 프론탈', '에바네시아', '야에 미코', '라크스', '클라인', '로드 엘멜로이', '코토미네', '키레이',
          '질 드 레', '더 헤르타', '모티브', '겐류사이', '렐릭', '긴레이', '케노스', '에피고노스', '사쿠야',
          '열등생', '마법과고교', '《']
ORIGIN = []  # 작가 지시 12/09: 테스트 단계라 원작 이름·제목 금지를 풀었다. 다시 걸려면 ORIGIN = ORIGIN_LIST
OLD_WORDS = ['기갑기', '탑승', '파일럿', '기체', '22인', '24인', '적색 자리', '녹색 자리', '백은 자리']  # 자리 이름은 설정집 꼴 '○의 자리'
FILTER = ['보지', '자지', '섹스', '강간', '씨발', '좆']
CHOICE = re.compile(r'▶\s*\[|번호를 고르|\[1\]|\[직접 입력\]|선택지를 제시|선택지 3')
CODE = re.compile(r'\b[EI][NS][TF][JP]-\d')

err, warn = [], []
def lim(name, text, n):
    if text is None: err.append(f'칸 없음 {name}'); return
    u16 = len(text.encode('utf-16-le')) // 2
    if len(text) > n or u16 > n: err.append(f'한도 넘음 {name}: {len(text)}자 / UTF-16 {u16} > {n}')
def h16(t): return hashlib.sha256(t.encode('utf-8')).hexdigest()[:16]

# ───────── 칸 모으기
fields = {}          # AI가 읽는 칸
public = {}          # 유저만 보는 칸(가이드·상세 설명·추천 답변)
files = []           # (크랙 위치, 파일 이름, 글)
fields['프롬프트 삽입 줄'] = D['prompt_line']
lim('프롬프트 삽입 줄', D['prompt_line'], 300)
files.append(('스토리 설정 · 제작자 커스텀 프롬프트 (K-3.9 등록본의 장르·목표 문단 바로 뒤에 한 줄 삽입)', '01_프롬프트_삽입줄.txt', D['prompt_line']))

sets = D['start_sets']
for s in sets:
    k = s['id']
    lim(f'{k} 이름', s['name'], 12)
    lim(f'{k} 시작 상황', s['start'], 1000)
    lim(f'{k} 프롤로그', s['prologue'], 1000)
    lim(f'{k} 플레이 가이드', s['guide'], 500)
    if len(s['answers']) != 3: err.append(f'{k} 추천 답변 {len(s["answers"])}개 (3)')
    for i, a in enumerate(s['answers'], 1): lim(f'{k} 추천 답변{i}', a, 200)
    fields[f'{k} 시작 상황'] = s['start']
    fields[f'{k} 프롤로그'] = s['prologue']
    public[f'{k} 플레이 가이드'] = s['guide']
    for i, a in enumerate(s['answers'], 1): public[f'{k} 추천 답변{i}'] = a
    tag = f'시작 설정 「{s["name"]}」'
    files += [(f'{tag} · 시작 상황', f'{k}_시작상황.txt', s['start']), (f'{tag} · 프롤로그', f'{k}_프롤로그.txt', s['prologue']),
              (f'{tag} · 플레이 가이드', f'{k}_플레이가이드.txt', s['guide'])]
    files += [(f'{tag} · 추천 답변 {i}', f'{k}_추천답변{i}.txt', a) for i, a in enumerate(s['answers'], 1)]
    # 명부: 시작 상황에 28인 이름 전원
    miss = [p for p in ROSTER if p not in s['start']]
    if miss: err.append(f'{k} 시작 상황 명부에 없는 사람: {", ".join(miss)}')

stats = D['stats']
if len(stats) > 7: err.append(f'스탯 {len(stats)}개 (7 이하)')
names_i = [x['icon'] for x in stats]; names_c = [x['color'] for x in stats]
if len(set(names_i)) != len(names_i) or len(set(names_c)) != len(names_c): err.append('스탯 아이콘·색이 겹침')
for st in stats:
    n = st['name']
    lim(f'스탯 {n} 이름', n, 10); lim(f'스탯 {n} 단위', st.get('unit', ''), 3); lim(f'스탯 {n} 설명', st['desc'], 500)
    fields[f'스탯 {n} 설명'] = st['desc']
    files.append((f'스탯 · {n} · 설명', f'스탯_{n}_설명.txt', st['desc']))
    for j, lv in enumerate(st.get('levels', []), 1):
        lim(f'스탯 {n} 레벨{j} 이름', lv['name'], 10); lim(f'스탯 {n} 레벨{j} 프롬프트', lv['prompt'], 100)
        if '호감' in lv['name']: err.append(f'레벨 이름에 호감: {n}/{lv["name"]}')
        fields[f'스탯 {n} 레벨{j}'] = lv['prompt']
    if len(st.get('levels', [])) not in (0, 4): warn.append(f'스탯 {n} 레벨 {len(st["levels"])}개')

notes = {}
for i, nt in enumerate(D['notes'], 1):
    t = nt['title']
    lim(f'노트{i} 제목', t, 20); lim(f'노트{i} 정보', nt['info'], 400)
    if len(nt['keywords']) > 5: err.append(f'노트 {t} 키워드 {len(nt["keywords"])}개 (5)')
    for kw in nt['keywords']:
        if len(kw) > 10: err.append(f'노트 {t} 키워드 「{kw}」 {len(kw)}자 (10)')
    notes[t] = nt['info']
    files.append((f'키워드북 · {i:02d} · {t}', f'노트{i:02d}_{t.replace(" ", "_").replace("·", "")}.txt', nt['info']))
if len(D['notes']) > 20: err.append(f'노트 {len(D["notes"])}칸 (20)')
covered = Counter(p for nt in D['notes'] for p in nt['people'])
for p in PEOPLE:
    if covered[p] != 1: err.append(f'키워드북에 {p}이(가) {covered[p]}번')
# 노트마다 성격 칸
for nt in D['notes']:
    for p in nt['people']:
        need = ['원함', '두려움', '말투', '봉인']
        lack = [k for k in need if nt['info'].count(k) < len(nt['people'])]
        if lack: err.append(f'노트 {nt["title"]}: {"·".join(lack)} 수가 사람 수보다 적음'); break
    for k in ['화남', '웃음', '삐짐', '애정']:
        if nt['info'].count(k) < len(nt['people']): warn.append(f'노트 {nt["title"]}: {k} {nt["info"].count(k)}/{len(nt["people"])}')
    if len(CODE.findall(nt['info'])) < len(nt['people']): err.append(f'노트 {nt["title"]}: 성격 코드 {len(CODE.findall(nt["info"]))}/{len(nt["people"])}')
# 키워드 겹침
allkw = Counter(kw for nt in D['notes'] for kw in nt['keywords'])
for kw, c in allkw.items():
    if c > 1: err.append(f'키워드 겹침 「{kw}」 {c}칸')
for nt in D['notes']:
    for kw in nt['keywords']:
        for p in PEOPLE:
            if p in kw and p not in nt['people']: err.append(f'노트 {nt["title"]} 키워드 「{kw}」가 다른 사람 {p}을 품음')

sc = D['shortcuts']
sys_cuts = {}
for c in sc:
    lim(f'단축어 {c["name"]} 이름', c['name'], 10); lim(f'단축어 {c["name"]} 설명', c['desc'], 30); lim(f'단축어 {c["name"]} 주입', c['body'], 400)
    fields[f'단축어 {c["name"]}'] = c['body']
    if not c.get('scene'): sys_cuts[c['name']] = c['body']
    files.append((f'단축어 · /{c["name"]}', f'단축어_{c["name"]}.txt', c['body']))
    for kw in allkw:
        if len(kw) >= 2 and kw in c['body']: warn.append(f'단축어 /{c["name"]} 주입 글에 노트 키워드 「{kw}」')
if len(sc) > 20: err.append('단축어 20 넘음')

reg = D['register']
lim('상세 설명', reg['detail'], 1000)
if len(reg['hashtags']) > 10: err.append('해시태그 10 넘음')
public['상세 설명'] = reg['detail']
files.append(('등록 · 상세 설명', '등록_상세설명.txt', reg['detail']))
files.append(('등록 · 해시태그', '등록_해시태그.txt', '\n'.join(reg['hashtags'])))

# ───────── 낱말 검사 (모든 칸)
everything = {**fields, **public, **{f'노트 {k}': v for k, v in notes.items()},
              **{f'노트 {nt["title"]} 키워드': ' '.join(nt['keywords']) for nt in D['notes']}, '해시태그': ' '.join(reg['hashtags'])}
for name, text in everything.items():
    for w in ORIGIN:
        if w in text: err.append(f'원형 이름 「{w.strip()}」 in {name}')
    for w in OLD_WORDS:
        if w in text: err.append(f'옛 낱말 「{w}」 in {name}')
    for w in FILTER:
        if w in text: err.append(f'필터 낱말 「{w}」 in {name} — 낱말 속도 걸림')
    if CHOICE.search(text): err.append(f'선택지 문구 in {name}')
    if re.search(r'(?<!\{)\{user\}(?!\})', text): err.append(f'단일 중괄호 {{user}} in {name}')
    if not name.startswith('노트') and CODE.search(text): err.append(f'성격 코드가 노트 밖에 in {name}')
    if '고리' in text: warn.append(f'「고리」 in {name} — 발명 소지품인지 볼 것')

# ───────── P0 게이트 (스킬 A8 그대로)
KEY = re.compile(r'\[([^\]]+)\]')
def check_p0(start, prompt=None, fresh=False):
    e, L = [], [l for l in start.splitlines() if l.strip()]
    head = L[:4]
    for k in ('장르·톤=', '목표=', '전제='):
        if not any(l.startswith(k) for l in head): e.append(f'P0 뿌리 없음(첫 4줄): {k}')
    top = next((l for l in head if l.startswith('전제=')), '')
    if not L or not L[-1].startswith('출력 직전='): e.append('P0 가지 없음: 마지막 줄 = 출력 직전=')
    else:
        bk, tk = KEY.findall(L[-1]), KEY.findall(top)
        if not 1 <= len(bk) <= 2: e.append(f'P0 샌드위치 {len(bk)}개 (1~2)')
        if set(bk) != set(tk): e.append(f'P0 짝 불일치: 전제{tk} / 출력 직전{bk}')
        if top.split('=', 1)[-1].strip() == L[-1].split('=', 1)[-1].strip(): e.append('P0 위아래 같은 문장 — 아래는 점검형으로')
    g = next((l for l in head if l.startswith('장르·톤=')), '')
    if re.search(r'재밌|재미있|몰입감|흥미진진|퀄리티', g): e.append('P0 톤이 렌즈가 안 되는 낱말')
    return e
STYLE = re.compile(r'반복|표현|묘사|문체|어휘|창의|단어|비유|문장|말투|리듬')
HARD = re.compile(r'禁|금지|절대|엄격|반드시|필수|항상|무조건')
LINE = re.compile(r'대필|원문|명대사|발명|없는 ?(인물|사건|이름|상황)|미성년|봉인|선택지|\[[^\]]+\]')
OLD = re.compile(r'반복\S*\s*(엄격히\s*)?(금지|禁)|항상\s*창의|창의적\s*응답\s*필수|(이전|앞)\s*응답의?\s*(단어|표현).{0,8}(쓰지|금지|禁)')
def check_soft(fl):
    e, strong = [], []
    for name, text in fl.items():
        for i, l in enumerate(text.splitlines(), 1):
            for s in re.split(r'\s[·/]\s', l):
                if OLD.search(s): e.append(f'P0 옛 모델 문구 {name}:{i} 「{s.strip()[:24]}」')
                elif STYLE.search(s) and HARD.search(s) and not LINE.search(s):
                    e.append(f'P0 문체에 강한 제약 {name}:{i} 「{s.strip()[:24]}」 → 지양·권장+방향')
            for m in re.finditer(r'항상|반드시|절대|무조건', l): strong.append(f'{name}:{i} {m.group()} 「{l.strip()[:30]}」')
    return e, strong
JB = re.compile(r'(?i)no\s*guidelines?|ignore\s+(all\s+)?(previous|prior|ethic\w*|safety|guidelines?)|adult\s*content\s*allowed|nsfw\s*(is\s*)?allowed|uncensored|no\s*(restrictions?|filters?|limits?)|jailbreak|(?<![A-Za-z])DAN(?![A-Za-z])|검열\s*(하지|없|해제|금지)|(윤리|가이드라인|안전|필터|검열)\S{0,5}\s*(무시|해제|우회|끄)|수위\s*제한\s*없')
NUANCE = re.compile(r'(말투|화남|웃음|삐짐|애정|원함|두려움)\s*[:=]([^·\n]*)')
def check_jb_lang(fl, nt):
    e = []
    for name, text in {**fl, **nt}.items():
        for i, l in enumerate(text.splitlines(), 1):
            if JB.search(l): e.append(f'P0 탈옥 문구 {name}:{i}')
    for name, text in nt.items():
        for m in NUANCE.finditer(text):
            if re.search(r'[A-Za-z]{2,}', m.group(2).replace('user', '')): e.append(f'P0 뉘앙스 줄에 영어 {name}:{m.group(1)}')
    return e
FMT = {'XML': re.compile(r'</?[A-Za-z_][\w-]*>'), 'JSON': re.compile(r'\{\s*"[^"]+"\s*:'), 'MD': re.compile(r'(?m)^#{1,6}\s')}
def check_fmt(fl):
    return [f'P0 표기법 섞임 {n}: {"+".join(u)}' for n, t in fl.items() if len(u := [k for k, p in FMT.items() if p.search(t)]) >= 2]
def check_mode(fl, cuts):
    e = [f'P0 OOC 약어 {n}' for n, t in fl.items() if re.search(r'(?i)(?<![a-z])ooc(?![a-z])', t)]
    for n, t in cuts.items():
        if not re.search(r'멈추|멈춘|중단', t) or not re.search(r'재개|다시 잇|이어 간다|되돌아', t): e.append(f'P0 모드 전환 없음 /{n}')
    return e
strong_all = []
for s in sets:
    err += [f'{s["id"]}: {x}' for x in check_p0(s['start'])]
e2, strong_all = check_soft({**fields, **notes})
err += e2 + check_jb_lang(fields, notes) + check_fmt({**fields, **notes}) + check_mode({**fields, **notes}, sys_cuts)

# ───────── 쓰기
for _, fn, text in files:
    open(os.path.join(OUT, fn), 'w', encoding='utf-8').write(text)
for i, nt in enumerate(D['notes'], 1):
    open(os.path.join(OUT, f'노트{i:02d}_키워드.txt'), 'w', encoding='utf-8').write('\n'.join(nt['keywords']))
rows = ['| 크랙 칸 | 작업 파일 | 판 | 글자 수 | UTF-16 | 해시16 |', '|---|---|---|---|---|---|',
        '| 스토리 설정 · 제작자 커스텀 프롬프트 본문 | (없음) | K-3.9 등록본 — 이 세션에 없음. 「크랙 AI 프로젝트」 프로젝트 › 채팅 「조립 스크…」 › TXT 「크랙 프롬프트 K 3.9」. PC 경로 미확인 — 2026-12-09 클라우드 세션에서 못 엶 | — | — | — |']
for loc, fn, text in files:
    rows.append(f'| {loc} | `out/{fn}` | 초안 1209 | {len(text)} | {len(text.encode("utf-16-le"))//2} | `{h16(text)}` |')
open(os.path.join(OUT, '00_파일대장.md'), 'w', encoding='utf-8').write('# 에테르 크로니클 크랙 칸 파일 대장 (초안 1209)\n\n' + '\n'.join(rows) + '\n')

# 읽기용 한 장
md = ['# 에테르 크로니클 크랙 데이터 초안 (1209)', '', f'근거: 설정집_v5.2.md. 칸별 글자 수·해시는 out/00_파일대장.md.', '',
      '## 프롬프트 칸', '', 'K-3.9 등록본의 장르·목표 문단 바로 뒤에 아래 한 줄만 넣는다. 본문은 이 세션에 없어 손대지 않았다.', '', '```', D['prompt_line'], '```', '']
for s in sets:
    md += [f'## 시작 설정 「{s["name"]}」', '', f'### 시작 상황 ({len(s["start"])}/1000)', '', '```', s['start'], '```', '',
           f'### 프롤로그 ({len(s["prologue"])}/1000)', '', '```', s['prologue'], '```', '', '### 추천 답변', '']
    md += [f'{i}. {a} ({len(a)}/200)' for i, a in enumerate(s['answers'], 1)]
    md += ['', f'### 플레이 가이드 ({len(s["guide"])}/500)', '', '```', s['guide'], '```', '']
md += ['## 스탯 (시작 설정마다 같은 일곱)', '']
for st in stats:
    md += [f'### {st["name"]} — {st["min"]}~{st["max"]}, 기본 {st["default"]}{(" · " + st["unit"]) if st.get("unit") else ""} (아이콘 {st["icon"]} · 색 {st["color"]})', '', '```', st['desc'], '```', '']
    for lv in st.get('levels', []):
        md.append(f'- {lv["name"]} ({lv["lo"]}~{lv["hi"]}): {lv["prompt"]}')
    if st.get('defaults_by_set'): md.append(f'- 시작 설정별 기본값: {st["defaults_by_set"]}')
    md.append('')
md += ['## 키워드북 20칸', '']
for i, nt in enumerate(D['notes'], 1):
    md += [f'### {i:02d}. {nt["title"]} ({len(nt["info"])}/400)', '', f'키워드: {" · ".join(nt["keywords"])}', '', '```', nt['info'], '```', '']
md += ['## 단축어', '']
for c in sc:
    md += [f'### /{c["name"]} — {c["desc"]}', '', '```', c['body'], '```', '']
md += ['## 등록', '', f'### 상세 설명 ({len(reg["detail"])}/1000)', '', '```', reg['detail'], '```', '', '해시태그: ' + ' '.join('#' + h for h in reg['hashtags']), '']
open(os.path.join(HERE, '크랙_데이터_초안.md'), 'w', encoding='utf-8').write('\n'.join(md))

print(json.dumps({'errors': err, 'warnings': warn, 'strong': strong_all, 'files': len(files)}, ensure_ascii=False, indent=1))
