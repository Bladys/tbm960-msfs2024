import re,sys,glob,io,json
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
ids=sys.argv[1:]
for f in sorted(glob.glob('*.jsonl')):
    appels={}
    for l in open(f,encoding='utf-8',errors='replace'):
        if 'WebFetch' not in l and not any(i in l for i in ids): continue
        try: d=json.loads(l)
        except Exception: continue
        c=(d.get('message') or {}).get('content')
        if not isinstance(c,list): continue
        for b in c:
            if not isinstance(b,dict): continue
            if b.get('type')=='tool_use' and b.get('name')=='WebFetch': appels[b['id']]=b['input'].get('url')
            if b.get('type')=='tool_result':
                s=json.dumps(b,ensure_ascii=False)
                for i in ids:
                    if i in s and b.get('tool_use_id') in appels: print(i,'<-',appels[b['tool_use_id']],' [',f[-12:-6],']')
