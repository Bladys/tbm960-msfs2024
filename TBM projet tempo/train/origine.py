import sys,json
f,mot=sys.argv[1:3]; L=open(f,encoding="utf-8",errors="replace").read().split("\n"); K=[i for i,l in enumerate(L) if mot in l]
print(len(L),K[:10])
for i in range(max(0,K[0]-int(sys.argv[3])),K[0]+2):
    try: d=json.loads(L[i])
    except Exception: continue
    c=d.get("message",{}).get("content")
    if isinstance(c,str): print(i,"TXT",c[:600]); continue
    for b in c or []:
        if b.get("type")=="text": print(i,"TEXTE",b["text"][:900])
        elif b.get("type")=="tool_use": print(i,"OUTIL",json.dumps(b["input"],ensure_ascii=False)[:1200])
        elif b.get("type")=="tool_result":
            r=b.get("content"); r=r if isinstance(r,str) else " | ".join(x.get("text","<image>") for x in r or []); print(i,"RESULTAT",r[:500])
