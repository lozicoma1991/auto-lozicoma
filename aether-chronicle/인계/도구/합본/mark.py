# 저장소 설정집_v5.2.md에서 오퍼스(12/09)가 고친 구절에만 표시를 단다. 표시를 걷으면 원문과 같아야 한다.
import json, re
SP = '/tmp/claude-0/s/108547347349/scratchpad'
SRC = '/home/user/auto-lozicoma/aether-chronicle/설정집/설정집_v5.2.md'
B = open(SRC, encoding='utf-8').read().split('\n')
A = open(f'{SP}/v52/v52.md', encoding='utf-8').read().split('\n')   # 오퍼스가 손대기 전(페이블 고침까지)
F = [  # (줄, 고친 뒤 구절, 고치기 전 구절, 까닭)
 (33, '해협을 함께 지키는 아서·가웨인·프론탈 말고는 평소에 떨어져 지낸다', '평소에는 떨어져 지낸다', '해협을 함께 지키는 세 사람과 "평소에 떨어져 지낸다"가 부딪혔다'),
 (37, '인물은 이 문서의 이름과 설정으로 움직인다.', '서술과 대사에 원형 인물의 이름이나 원작 제목을 꺼내지 않고, 이 문서의 이름과 설정으로만 말한다.', '12/09 작가 말 "원작 이름 금지도 풀어"(테스트 단계)를 따라 고쳤다. 고치기 전 문장은 작가 v5.1의 것이다'),
 (38, '세베루스의 속,', '', '비공개 목록에 세베루스가 빠져 있었다'),
 (74, '해협을 함께 지키는 아서·가웨인·프론탈 말고는 평소에 떨어져 지낸다', '평소에는 떨어져 지낸다', '33행과 같은 까닭'),
 (221, '맡은 전선이 달라 좀처럼 마주치지 않는다', '전역이 달라 만나지 않는다', '"만나지 않는다"가 관계 그물의 다른 줄과 부딪혔다'),
 (334, '적의 자리 · ', '', '가웨인의 자리가 모티브 줄에 없었다'),
 (353, '유적 해석관 엘멜로이 2세를', '해석가를', '"해석가"가 누구인지 이름이 없었다'),
 (369, '해석관 엘멜로이 2세와 백은', '해석가와 백은', '353행과 같은 까닭'),
 (505, '해협 경계선 안을 벗어나지 않는다. 구호선과 교환선을 호위하는 무색 자리의 전용 갑주 한 벌만 선 밖으로 나간다', '본토를 벗어나지 않는다', '"본토를 벗어나지 않는다"가 해협 방어와 구호선 호위와 부딪혔다'),
 (515, '『낙검』', '『낙검』(가칭)', '"(가칭)"을 뺐다. 이름을 정하는 일은 작가 몫이다'),
]
REVERTED = {353: '원정을 따라다닌 해석가를 지금도', 369: '해석가와 백은: 유물 사건의 순서다.', 505: '수가 적다. 본토를 벗어나지 않는다 |', 515: '『낙검』(가칭)'}
SEAT = (next(i+1 for i,l in enumerate(B) if l=='**일곱 자리**'), 107, '일곱 자리 표 · 겹치지 않게 가르는 줄 · 자리 없는 넷 표', '페이블 답신 9-나 4절의 표를 오퍼스가 세계 장에 옮겨 넣었다. 옮기며 근거 줄 번호를 빼고 "해석가"를 "유적 해석관 엘멜로이 2세"로 바꿨다. **12/12 작가 승인으로 꼬리말 셋을 페이블 답신 글자로 되살렸다**: 시즈카 줄의 「487행을 내릴지는 작가가 정한다」(487행은 그때 줄 번호이고 지금은 585행이다), 히자쿠라 줄과 엘멜로이 2세 줄의 「이름 후보」')
ROW = (next(i+1 for i,l in enumerate(B) if l.startswith('| 아우렐리우스 → 세베루스')), '아우렐리우스 → 세베루스 줄', '관계 그물에 세베루스로 가는 줄이 하나도 없었다')
out = list(B); changes = []
def add(line, after, before, why):
    changes.append({'no': f'O{len(changes)+1}', 'line': line, 'before': before, 'after': after, 'why': why}); return changes[-1]['no']
for ln, new, old, why in sorted(F + [(SEAT[0], None, None, None), (ROW[0], None, None, None)], key=lambda x: x[0]):
    if ln == SEAT[0]:
        no = add(SEAT[0], SEAT[2], '', SEAT[3])
        out[SEAT[0] - 1] = f'> 〔수정여지 {no}〕 이 아래 「일곱 자리」부터 「자리 없는 넷」까지는 오퍼스가 12/09에 페이블 답신 9-나 4절에서 옮겨 넣었다. 자리를 옮기거나 빼도 된다.\n\n' + out[SEAT[0] - 1]
        continue
    if ln == ROW[0]:
        no = add(ROW[0], B[ROW[0] - 1], '', ROW[2])
        assert B[ROW[0] - 1].startswith('| 아우렐리우스 → 세베루스')
        out[ROW[0] - 1] = B[ROW[0] - 1].rstrip()[:-1].rstrip() + f' 〔수정여지 {no}〕 |'
        continue
    if ln in REVERTED:
        tgt = REVERTED[ln]
        hits = [i + 1 for i, l in enumerate(B) if tgt in l]
        ln2 = min(hits, key=lambda h: abs(h - ln))
        assert old in B[ln2 - 1], (ln, old)
        c = changes.append({'no': f'O{len(changes)+1}', 'line': ln2, 'before': old, 'after': new, 'why': why + ' → **12/12 작가 승인으로 되돌렸다.** 지금 본문은 \'고치기 전\' 글이다'})
        continue
    hits = [i + 1 for i, l in enumerate(B) if new in l and (old == '' or True)]
    if ln not in hits:
        ln = min(hits, key=lambda h: abs(h - ln)) if hits else ln
    s = out[ln - 1]
    assert s.count(new) == 1, (ln, new, s[:120])
    no = add(ln, new, old, why)
    out[ln - 1] = s.replace(new, f'⟪{new}⟫〔수정여지 {no}〕')
body = '\n'.join(out)
# 되돌림 검사: 표시를 걷으면 원문
plain = re.sub(r'〔수정여지 O\d+〕', '', body).replace('⟪', '').replace('⟫', '')
plain = re.sub(r'> 이 아래 「일곱 자리」[^\n]*\n\n', '', plain.replace('> 〔', '> 〔'))
plain = re.sub(r'>  이 아래 「일곱 자리」[^\n]*\n\n', '', plain)
plain = plain.replace(' |\n', '|\n') if False else plain
orig = '\n'.join(B)
d = [i for i, (x, y) in enumerate(zip(plain.split('\n'), B)) if x != y]
print('차이 나는 줄', [(i + 1) for i in d][:5])
for i in d: print(repr(plain.split('\n')[i][-60:]), '\n', repr(B[i][-60:]))
open(f'{SP}/book/body_marked.md', 'w', encoding='utf-8').write(body)
json.dump(changes, open(f'{SP}/book/opus_changes.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(changes), '곳')
