import json,sys,re,io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding="utf-8",errors="replace")
p,mot=sys.argv[1],sys.argv[2]; w=int(sys.argv[3]) if len(sys.argv)>3 else 200; mx=int(sys.argv[4]) if len(sys.argv)>4 else 12; n=0
def walk(o):
    if isinstance(o,str): yield o
    elif isinstance(o,dict):
        for k,v in o.items():
            if k in ('data','signature'): continue
            yield from walk(v)
    elif isinstance(o,list):
        for v in o: yield from walk(v)
for i,l in enumerate(open(p,encoding='utf-8')):
    try: o=json.loads(l)
    except: continue
    for s in walk(o.get('message',o)):
        for m in re.finditer(mot,s):
            a=max(0,m.start()-w); print('--- ligne',i,':',s[a:m.end()+w].replace('\n',' | ')); n+=1
            if n>=mx: sys.exit()
            break
