# inventory of the photographs stored by WebFetch in this session (all agents), with their source address, de-duplicated
import json,glob,re,hashlib,os,sys
from PIL import Image
ROOT=sys.argv[1]; OUT=sys.argv[2]
url={}
for f in glob.glob(ROOT+'/subagents/**/*.jsonl',recursive=True):
    ids={}
    for line in open(f,encoding='utf-8',errors='replace'):
        try: j=json.loads(line)
        except Exception: continue
        c=j.get('message',{}).get('content')
        if isinstance(c,list):
            for b in c:
                if b.get('type')=='tool_use' and b.get('name')=='WebFetch': ids[b['id']]=b['input'].get('url')
                if b.get('type')=='tool_result' and b.get('tool_use_id') in ids:
                    s=json.dumps(b.get('content'),ensure_ascii=False)
                    for m in re.findall(r'(webfetch-\d+-\w+\.\w+)',s): url[m]=ids[b['tool_use_id']]
seen={}; rows=[]
for f in sorted(glob.glob(ROOT+'/tool-results/webfetch-*')):
    n=os.path.basename(f)
    if not n.lower().endswith(('jpg','jpeg','png','webp')): continue
    try: im=Image.open(f); sz=im.size
    except Exception: continue
    h=hashlib.md5(open(f,'rb').read()).hexdigest()
    if h in seen: continue
    seen[h]=n; rows.append((n,sz,url.get(n)))
json.dump(rows,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(rows))
