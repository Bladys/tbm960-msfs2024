# url_de.py root file1 file2 ... : URL given to WebFetch for each stored file
import sys,re,glob,json
root=sys.argv[1]; want=sys.argv[2:]
urls={}; found={}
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
                if b.get('type')=='tool_use' and b.get('name')=='WebFetch': calls[b['id']]=(b.get('input') or {}).get('url')
                elif b.get('type')=='tool_result':
                    s=json.dumps(b.get('content'),ensure_ascii=False)
                    for w in want:
                        if w in s and b.get('tool_use_id') in calls and w not in found: found[w]=calls[b['tool_use_id']]
for w in want: print(w,'->',found.get(w))
