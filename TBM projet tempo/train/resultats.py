import sys,json,io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding="utf-8")
f=sys.argv[1]; k=int(sys.argv[2]) if len(sys.argv)>2 else None
L=[json.loads(l) for l in open(f,encoding="utf-8") if '"type":"result"' in l]
for i,d in enumerate(L):
    r=d.get("result"); 
    if k is None: print(i, d.get("agentId"), (list(r.keys()) if isinstance(r,dict) else type(r).__name__), len(json.dumps(r,ensure_ascii=False)))
    elif i==k: print(json.dumps(r,ensure_ascii=False,indent=1))
