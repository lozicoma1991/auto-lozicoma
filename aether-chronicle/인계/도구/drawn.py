import json, subprocess, re, sys
D='aether-chronicle/image-prompts/design/'
files=subprocess.run(['git','-c','core.quotepath=off','diff','--name-only','ec153fb~1','ec153fb','--',D],capture_output=True,text=True).stdout.split('\n')
files=[f for f in files if f.endswith('.json')]
def walk(a,b,path,out):
    if isinstance(a,dict) and isinstance(b,dict):
        for k in a:
            if k in b: walk(a[k],b[k],path+[k],out)
    elif isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
        for i,(x,y) in enumerate(zip(a,b)):
            lab=i
            if isinstance(x,dict):
                lab=x.get('job_id') or x.get('key') or x.get('id') or x.get('name') or i
                if x.get('name') and lab!=x.get('name'): lab=f"{x['name']} {lab}"
            walk(x,y,path+[lab],out)
    elif isinstance(a,str) and isinstance(b,str) and a!=b:
        out.append((path,a,b))
    elif a!=b: out.append((path,json.dumps(a,ensure_ascii=False),json.dumps(b,ensure_ascii=False)))
res={}
for f in files:
    old=json.loads(subprocess.run(['git','show','ec153fb~1:'+f],capture_output=True,text=True).stdout)
    new=json.loads(subprocess.run(['git','show','ec153fb:'+f],capture_output=True,text=True).stdout)
    out=[]; walk(old,new,[],out)
    en=[(p,a,b) for p,a,b in out if len(re.findall(r'[A-Za-z]',a))>len(re.findall(r'[가-힣]',a))]
    res[f]=(out,en)
    print(f.split('design/')[1], '바뀐 값',len(out),'영어 글',len(en))
json.dump({f:[{'path':[str(x) for x in p],'old':a,'new':b} for p,a,b in en] for f,(o,en) in res.items()},open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
