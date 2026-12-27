import re,sys,glob,collections,io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
mots=sys.argv[1:]; out=collections.defaultdict(collections.Counter)
for f in glob.glob('*.jsonl'):
    t=open(f,encoding='utf-8',errors='replace').read()
    for m in mots:
        for x in re.finditer(m,t):
            s=t[max(0,x.start()-260):x.end()+260]
            for u in re.findall(r'https?://[^\s"\'\\<>)\]]+',s): out[m][u[:220]]+=1
for m in mots:
    print('##',m)
    for u,n in out[m].most_common(9): print('  ',n,u)
