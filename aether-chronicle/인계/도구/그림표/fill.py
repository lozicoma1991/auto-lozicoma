import json, re, sys
V2 = '/tmp/claude-0/s/108547347349/scratchpad/review/v2/'
OUT = '/home/user/auto-lozicoma/aether-chronicle/image-prompts/design/클라우드_제안_1211_그림_상황_표.md'
t = open(V2 + 'template.md', encoding='utf-8').read()
N = json.load(open(V2 + 'numbers.json', encoding='utf-8'))
matrix = open(V2 + 'matrix.md', encoding='utf-8').read().strip()
matrix = matrix.replace('| 묶음 |', '| 무리 |', 1)
fills = open(V2 + 'fills.md', encoding='utf-8').read().strip()

# --- matrix dict
COLS = ['기본','웃음','화남','삐짐','슬픔','놀람','당황','각오','애정','지휘','교섭','휴식','전투','술식','부상','등장']
M = {}
for line in matrix.splitlines()[2:]:
    c = [x.strip() for x in line.strip().strip('|').split('|')]
    if c[0] in ('가', '나', '다'):
        M[c[1]] = dict(zip(COLS, c[2:18]))
assert len(M) == 28
new = lambda p, c: M[p][c] == '●'
assert sum(new(p, c) for p in M for c in COLS) == 366

# --- old prompts landing on ● cells
OLD20 = ['아우렐리우스','슈나이젤','아이젠','제리에','코넬리아','유페미아','아글라이아','바론','길버트','리본즈','헤르타','타츠야','미유키','우르키오라','렌','크루제','시즈카','아서','가웨인','랜슬롯']
OLDC = ['기본','웃음','화남','슬픔','놀람','당황','각오','지휘','교섭','휴식','전투','술식','부상']
skip = {('길버트','전투'),('길버트','술식'),('길버트','부상'),('시즈카','전투'),('시즈카','술식'),('시즈카','부상'),('아이젠','전투'),('아이젠','술식'),('아이젠','부상')}
usable = [(p, c) for p in OLD20 for c in OLDC if (p, c) not in skip]
assert len(usable) == 251
on_new = sum(new(p, c) for p, c in usable)
print('old prompts usable', len(usable), 'on ● cells', on_new)

# --- marks landing on ● cells
MARK = [('유페미아','화남'),('유페미아','삐짐'),('세베루스','화남'),('세베루스','삐짐'),('우르키오라','애정'),('가웨인','화남'),('랜슬롯','삐짐'),('아서','화남'),('프론탈','화남'),('프론탈','삐짐'),('미유키','삐짐'),('슈나이젤','애정'),('다이카쿠','삐짐'),('히자쿠라','화남'),('히자쿠라','삐짐'),('엘멜로이','웃음'),('헤르타','화남'),('헤르타','삐짐'),('리본즈','애정'),('아이젠','애정'),('길버트','애정'),('크루제','애정'),('세키','삐짐'),('바론','삐짐')]
assert len(MARK) == 24
mk_new = [m for m in MARK if new(*m)]
print('marked on ●', len(mk_new), mk_new)

# --- stage numbers
st1 = N['s1'] + 3 + N['s1b']; st2 = N['s2a'] + N['s2b']; st3 = N['s3']; st4 = N['s4']; st5 = N['s5'] + 3
assert st1 + st2 + st3 + st4 + st5 == 372
f1 = N['f1b']; f2 = N['f2a']; f3 = N['f3'] + N['f2b']; f4 = N['f4']; f5 = N['f5']
assert f1 + f2 + f3 + f4 + f5 == 82
cum = [st1, st1 + st2, st1 + st2 + st3, st1 + st2 + st3 + st4, 372]
rep = {'N_NEW': 366, 'N_DRAW': 372, 'N_RE': 82, 'S1B': N['s1b'], 'S2A': N['s2a'], 'S2B': N['s2b'], 'S5': N['s5'],
       'ST1': st1, 'ST2': st2, 'ST3': st3, 'ST4': st4, 'ST5': st5, 'F1': f1, 'F2': f2, 'F3': f3, 'F4': f4, 'F5': f5,
       'CUM1': cum[0], 'CUM2': cum[1], 'CUM3': cum[2], 'CUM4': cum[3], 'CUM5': cum[4],
       'MATRIX': matrix, 'FILLS': fills, 'OLD_ON_NEW': on_new, 'MK_NEW': len(mk_new), 'MK_RE': 24 - len(mk_new)}
print({k: v for k, v in rep.items() if k not in ('MATRIX', 'FILLS')})
for k, v in rep.items():
    t = t.replace('{{' + k + '}}', str(v))
left = re.findall(r'\{\{[A-Z0-9_]+\}\}', t)
assert not left, left
if '--write' in sys.argv:
    open(OUT, 'w', encoding='utf-8').write(t)
    print('written', len(t), 'chars', t.count('\n') + 1, 'lines')
