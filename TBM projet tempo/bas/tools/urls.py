import sys,json,re
ids={}; out={}
for line in open(sys.argv[1],encoding='utf-8'):
    try: d=json.loads(line)
    except Exception: continue
    m=d.get('message') or {}
    c=m.get('content')
    if not isinstance(c,list): continue
    for b in c:
        if not isinstance(b,dict): continue
        if b.get('type')=='tool_use' and b.get('name')=='WebFetch': ids[b['id']]=b['input'].get('url')
        if b.get('type')=='tool_result' and b.get('tool_use_id') in ids:
            t=json.dumps(b.get('content')); 
            for k in re.findall(r'webfetch-\d+-(\w+)\.(?:jpg|webp|png|pdf|jpeg)',t): out[k]=ids[b['tool_use_id']]
for k in sys.argv[2:]: print(k,out.get(k))
