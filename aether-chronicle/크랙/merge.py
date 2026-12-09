# parts/A.json(시작 설정·스탯·단축어·프롬프트 줄·등록) + parts/B.json(키워드북) → data.json
# 쓰는 법: python3 merge.py && python3 build.py
import json, os
H = os.path.dirname(os.path.abspath(__file__))
d = {'prompt_line': '', 'start_sets': [], 'stats': [], 'notes': [], 'shortcuts': [], 'register': {'detail': '', 'hashtags': []}}
for p in ('A', 'B'):
    f = os.path.join(H, 'parts', p + '.json')
    if os.path.exists(f):
        d.update(json.load(open(f, encoding='utf-8')))
json.dump(d, open(os.path.join(H, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('data.json:', {k: len(v) if isinstance(v, (list, str)) else '…' for k, v in d.items()})
