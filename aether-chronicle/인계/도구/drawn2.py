import json, subprocess, re, os, sys
R='/home/user/auto-lozicoma/'; D='aether-chronicle/image-prompts/design/'
os.chdir(R)
def gs(rev,f): return json.loads(subprocess.run(['git','show',f'{rev}:{f}'],capture_output=True,text=True).stdout)
imgs=[x[:-4] for x in os.listdir('aether-chronicle/설정집/그림')]
norm=lambda s: re.sub(r'[\s·_\-]','',s)
rows=[]
def passed(name,label):
    hit=[i for i in imgs if i.split('_')[0].replace(' ','')==name.replace(' ','') and norm(label) and norm(label) in norm('_'.join(i.split('_')[2:]))]
    return hit
for f in ['designs_15칸.json','designs_역전6칸.json']:
    o=gs('ec153fb~1',D+f); n=gs('ec153fb',D+f)
    for co,cn in zip(o['characters'],n['characters']):
        for do,dn in zip(co['designs'],cn['designs']):
            for k in ('tags','sentence'):
                if do.get(k)!=dn.get(k):
                    rows.append(dict(file=f,who=co['name'],slot=do.get('slot'),label_now=dn.get('label_ko'),label_then=do.get('label_ko'),field=k,then=do[k],now=dn[k],imgs=passed(co['name'],do.get('label_ko','')) or passed(co['name'],dn.get('label_ko',''))))
json.dump(rows,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
seen=set()
for r in rows:
    k=(r['file'],r['who'],r['slot'])
    if k in seen: continue
    seen.add(k); print(r['file'][8:-5],r['who'],r['slot'],r['label_then'],'→',r['label_now'],'| 통과 그림:',r['imgs'])
print(len(seen),'칸')
