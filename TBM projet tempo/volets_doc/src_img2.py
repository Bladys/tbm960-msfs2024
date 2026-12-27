import sys,glob,io,json
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
ids=sys.argv[1:]
for f in sorted(glob.glob('**/*.jsonl',recursive=True)):
    appels={}; n=0
    for l in open(f,encoding='utf-8',errors='replace'):
        if 'WebFetch' not in l and not any(i in l for i in ids): continue
        try: d=json.loads(l)
        except Exception: continue
        c=(d.get('message') or {}).get('content')
        if not isinstance(c,list): continue
        for b in c:
            if not isinstance(b,dict): continue
            if b.get('type')=='tool_use' and b.get('name')=='WebFetch': appels[b['id']]=b['input'].get('url')
            elif b.get('type')=='tool_result':
                s=json.dumps(b,ensure_ascii=False)
                for i in ids:
                    if i in s:
                        n+=1
                        if n<4: print(i,'<-',appels.get(b.get('tool_use_id')),'|',f[-60:],'|',s[max(0,s.find(i)-160):s.find(i)+60].replace('\n',' '))
