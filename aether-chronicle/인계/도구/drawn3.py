import json, difflib, re, os
S='/tmp/claude-0/s/108547347349/scratchpad/revert/'
OUT='/home/user/auto-lozicoma/aether-chronicle/image-prompts/design/'
cells=json.load(open(S+'cells.json',encoding='utf-8')); other=json.load(open(S+'drawn.json',encoding='utf-8'))
def frag(a,b):
    A=[x.strip() for x in a.split(',')]; B=[x.strip() for x in b.split(',')]
    if len(A)<4:  # 문장: 낱말 단위
        A=a.split(); B=b.split()
    sm=difflib.SequenceMatcher(None,A,B,autojunk=False); out=[]
    j=', ' if ',' in a and len(a.split(','))>=4 else ' '
    for t,i1,i2,j1,j2 in sm.get_opcodes():
        if t!='equal': out.append((j.join(A[i1:i2]) or '(없음)', j.join(B[j1:j2]) or '(뺌)'))
    return out
rec={'about':'12/09 09:31 커밋 ec153fb(기체·메카 낱말 바꾸기)가 덮어쓴 영어 글의 앞·뒤. then = 그 커밋 바로 앞의 글(그때까지 그린 그림은 이 글로 그렸다), now = 지금 목록의 글. 12/12 작가 승인으로 되살림. 목록 파일 자체는 고치지 않았다.','cells':[], 'others':[]}
by={}
for r in cells: by.setdefault((r['file'],r['who'],r['slot']),{'file':r['file'],'who':r['who'],'slot':r['slot'],'label_then':r['label_then'],'label_now':r['label_now'],'passed_images_1209':r['imgs']})[r['field']]={'then':r['then'],'now':r['now']}
rec['cells']=list(by.values())
for f,v in other.items():
    n=f.split('design/')[1]
    if n.startswith('designs_15') or n.startswith('designs_역전'): continue
    seen={}
    for x in v:
        p=[q for q in x['path']]
        key=(x['old'],x['new'])
        seen.setdefault(key,[]).append('/'.join(p))
    for (o,nw),paths in seen.items(): rec['others'].append({'file':n,'where':paths if len(paths)<=3 else [paths[0],f'… 같은 글 {len(paths)}곳',paths[-1]],'then':o,'now':nw})
json.dump(rec,open(OUT+'그릴_때_쓴_글_1209.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
P=[c for c in rec['cells'] if c['passed_images_1209']]; Q=[c for c in rec['cells'] if not c['passed_images_1209']]
L=['# 그릴 때 쓴 글 — 12/09 낱말 바꾸기 앞의 영어 주문문','',
'〔Claude가 12/12에 만들었다 · 작가 승인(전체 재점검 7절 9번) · 고치거나 지워도 된다〕','',
'- 12/09 09:31에 기체·메카 계열 낱말을 갑주·전투복으로 바꾸면서(커밋 ec153fb) 이미 그려서 통과한 칸의 영어 주문문까지 표시 없이 덮어썼다. 그래서 저장소의 글과 PC가 실제로 그린 글이 달라졌다.',
'- 이 파일은 그 앞의 글을 지금 글 옆에 되살린 것이다. **목록 파일(`designs_15칸.json`, `designs_역전6칸.json`, `design_jobs.json` 등)은 고치지 않았다.** PC 스크립트가 읽는 파일이라 칸을 늘리지 않고 옆 파일로 두었다.',
'- 글 전체(앞·뒤)는 `그릴_때_쓴_글_1209.json`에 있다. 아래 표는 바뀐 낱말만 보인다.',
f'- 바뀐 칸은 {len(rec["cells"])}칸이다. 12/09 합본 때 통과 그림이 저장소에 있던 칸이 {len(P)}칸, 그때 통과 그림이 없던 칸이 {len(Q)}칸이다. 뒤쪽 {len(Q)}칸은 그 뒤에 새 글로 그려졌을 수 있다(PC 기록으로 확인할 것).',
'- 옛 글로 아주 되돌릴지는 작가가 정한다. 되돌리면 pilot 계열 낱말이 주문문에 다시 들어간다.','']
def table(cs,title):
    L.extend([f'## {title}','','| 목록 | 인물 | 칸 | 그때 이름 → 지금 이름 | 그릴 때 쓴 낱말 → 지금 낱말 | 통과 그림 |','| :--- | :--- | :--- | :--- | :--- | :--- |'])
    for c in cs:
        fr=[]
        for k in ('tags','sentence'):
            if k in c:
                for a,b in frag(c[k]['then'],c[k]['now']): fr.append(f'{"태그" if k=="tags" else "문장"}: `{a}` → `{b}`')
        nm=c['label_then'] if c['label_then']==c['label_now'] else f"{c['label_then']} → {c['label_now']}"
        L.append(f"| {c['file'][8:-5]} | {c['who']} | {c['slot']} | {nm} | {'<br>'.join(fr).replace('|','｜')} | {', '.join(c['passed_images_1209']) or '—'} |")
    L.append('')
table(P,f'가. 통과 그림이 있던 칸 ({len(P)})'); table(Q,f'나. 그때 통과 그림이 없던 칸 ({len(Q)})')
L.extend([f'## 다. 랜슬롯 묶음과 그 밖 ({len(rec["others"])})','','| 파일 | 자리 | 그릴 때 쓴 낱말 → 지금 낱말 |','| :--- | :--- | :--- |'])
for o in rec['others']:
    fr=[f'`{a}` → `{b}`' for a,b in frag(o['then'],o['now'])]
    L.append(f"| {o['file']} | {'<br>'.join(o['where'])} | {'<br>'.join(fr).replace('|','｜')} |")
L.append('')
open(OUT+'그릴_때_쓴_글_1209.md','w',encoding='utf-8').write('\n'.join(L))
print(len(rec['cells']),len(P),len(Q),len(rec['others']))
