import re,sys,glob,io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
m=sys.argv[1]; w=int(sys.argv[2]); n=int(sys.argv[3]); vu=set()
for f in sorted(glob.glob('*.jsonl')):
    t=open(f,encoding='utf-8',errors='replace').read()
    for x in re.finditer(m,t):
        s=t[max(0,x.start()-w):x.end()+w].replace('\\n','\n').replace('\\\\','\\')
        k=s[w-60:w+60]
        if k in vu: continue
        vu.add(k); print('##',f[-24:],x.start()); print(s); print()
        n-=1
        if n<=0: sys.exit()
