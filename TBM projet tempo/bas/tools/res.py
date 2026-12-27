import sys,json
ids={}
for line in open(sys.argv[1],encoding='utf-8'):
    try: d=json.loads(line)
    except Exception: continue
    c=(d.get('message') or {}).get('content')
    if not isinstance(c,list): continue
    for b in c:
        if not isinstance(b,dict): continue
        if b.get('type')=='tool_use' and b.get('name')=='WebFetch' and any(k in b['input'].get('url','') for k in sys.argv[2:]): ids[b['id']]=b['input']['url']
        if b.get('type')=='tool_result' and b.get('tool_use_id') in ids:
            t=b.get('content'); t=t if isinstance(t,str) else ' '.join(x.get('text','') for x in t if isinstance(x,dict))
            print('##',ids[b['tool_use_id']],'\n',t[:900].encode('ascii','replace').decode(),'\n')
