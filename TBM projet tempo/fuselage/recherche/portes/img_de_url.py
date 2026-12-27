# img_de_url.py root regex : stored file(s) for WebFetch URLs matching regex
import sys,re,glob,json
root=sys.argv[1]; rx=re.compile(sys.argv[2]); seen=set()
for p in glob.glob(root+'/subagents/**/*.jsonl',recursive=True):
    calls={}
    with open(p,encoding='utf-8',errors='replace') as f:
        for l in f:
            if 'WebFetch' not in l and 'webfetch-' not in l: continue
            try: o=json.loads(l)
            except Exception: continue
            c=(o.get('message') or {}).get('content')
            if not isinstance(c,list): continue
            for b in c:
                if not isinstance(b,dict): continue
                if b.get('type')=='tool_use' and b.get('name')=='WebFetch': calls[b['id']]=(b.get('input') or {}).get('url') or ''
                elif b.get('type')=='tool_result' and b.get('tool_use_id') in calls:
                    u=calls[b['tool_use_id']]
                    if not rx.search(u): continue
                    s=json.dumps(b.get('content'),ensure_ascii=False)
                    for w in re.findall(r'webfetch-\d+-\w+\.\w+',s):
                        if (u,w) not in seen: seen.add((u,w)); print(w,u[:200])
