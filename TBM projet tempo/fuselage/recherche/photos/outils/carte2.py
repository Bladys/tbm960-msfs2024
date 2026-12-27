import sys,json,re,collections
use={}; out=collections.OrderedDict()
for line in open(sys.argv[1],encoding="utf-8",errors="replace"):
    try: o=json.loads(line)
    except Exception: continue
    c=(o.get("message") or {}).get("content")
    if not isinstance(c,list): continue
    for b in c:
        if b.get("type")=="tool_use" and b.get("name")=="WebFetch": use[b["id"]]=b["input"].get("url","")
        if b.get("type")=="tool_result" and b.get("tool_use_id") in use:
            f=re.search(r"webfetch-(\d+-\w+\.\w+)",json.dumps(b.get("content")))
            if f: out[f.group(1)]=use[b["tool_use_id"]]
pat=re.compile(sys.argv[2],re.I)
for f,u in out.items():
    if pat.search(u) or pat.search(f): print(f,u)
print("total",len(out))
