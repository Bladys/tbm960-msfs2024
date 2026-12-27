import sys,json,re
f=sys.argv[1]; motif=sys.argv[2]; n=int(sys.argv[3]) if len(sys.argv)>3 else 12; L=int(sys.argv[4]) if len(sys.argv)>4 else 700
k=0
for i,l in enumerate(open(f,encoding="utf-8")):
    try: d=json.loads(l)
    except Exception: continue
    m=d.get("message",{}); c=m.get("content")
    if isinstance(c,str): c=[{"type":"text","text":c}]
    for b in c or []:
        t=b.get("text") or json.dumps(b.get("input") or b.get("content") or "",ensure_ascii=False)
        for x in re.finditer(motif,t):
            print(f"--- ligne {i} {m.get('role')} {b.get('type')}:", t[max(0,x.start()-L//2):x.start()+L//2].replace("\\n","\n")); k+=1
            break
        if k>=n: sys.exit()
