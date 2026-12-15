"""python merge.py 는 오르비스 시안, python merge.py --legacy 는 기존 등록 준비본."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--legacy', action='store_true')
legacy = parser.parse_args().legacy
dest = HERE if legacy else HERE / '오르비스'
prefix = '' if legacy else '오르비스_'
data = {} if legacy else {'edition': '오르비스_v0.1'}
for side in ('A', 'B'):
    src = HERE / 'parts' / (prefix + side + '.json')
    part = json.loads(src.read_text(encoding='utf-8-sig'))
    overlap = data.keys() & part.keys()
    if overlap:
        raise ValueError(f'{src.name} 중복 필드 {sorted(overlap)}')
    data.update(part)
if not legacy and set(data) != {'edition', 'prompt', 'start_sets', 'stats', 'notes', 'shortcuts'}:
    raise ValueError('오르비스는 본문·시작·스탯·노트·단축어만 취합합니다.')
dest.mkdir(exist_ok=True)
with (dest / 'data.json').open('w', encoding='utf-8', newline='\n') as output:
    json.dump(data, output, ensure_ascii=False, indent=1)
print(dest.name + '/data.json', {k: len(v) for k, v in data.items() if isinstance(v, (list, str))})
