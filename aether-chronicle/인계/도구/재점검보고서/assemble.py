#!/usr/bin/env python3
"""보고서 조각을 한 파일로 엮는다. 남은 {{...}} 자리와 금지 낱말을 검사한다."""
import re, sys, pathlib
D = pathlib.Path('/tmp/claude-0/s/108547347349/scratchpad/review')
OUT = pathlib.Path('/home/user/auto-lozicoma/aether-chronicle/점검/전체_재점검_1211.md')
order = ['report_part0.md', 'report_part1.md', 'report_part3.md', 'report_part2.md', 'report_part4.md', 'report_part5.md', 'report_part6.md']
subs = {}
for k in ('IMG_SUMMARY', 'IMG_REC', 'IMG_STATE'):
    f = D / f'sub_{k}.md'
    if f.exists():
        subs[k] = f.read_text(encoding='utf-8').strip()
parts = []
for name in order:
    t = (D / name).read_text(encoding='utf-8').strip()
    parts.append(t)
text = '\n\n'.join(parts)
# 조각 사이 구분선 정리
text = re.sub(r'\n---\n(?=\n## )', '\n', text)          # 있던 구분선을 걷고
text = re.sub(r'\n\n(## )', r'\n\n---\n\n\1', text)    # 큰 절 앞마다 하나씩 다시 넣는다
for _ in range(2):
    for k, v in subs.items():
        text = text.replace('{{' + k + '}}', v)
left = re.findall(r'\{\{[A-Z_]+\}\}', text)
heads = re.findall(r'(?m)^(#{1,3}) (.+)$', text)
if '--check' in sys.argv:
    for h, t in heads:
        print(h, t)
    print('남은 자리:', left)
    bad = [w for w in ('GPT', 'gpt', '하이쿠 탓') if w in text]
    print('글자 수:', len(text), '걸린 낱말:', bad)
else:
    if left:
        sys.exit(f'남은 자리가 있다: {left}')
    OUT.write_text(text + '\n', encoding='utf-8')
    print('wrote', OUT, len(text))
