import sys,re,glob,json
root,pat=sys.argv[1],sys.argv[2]; w=int(sys.argv[3]) if len(sys.argv)>3 else 200; mx=int(sys.argv[4]) if len(sys.argv)>4 else 12
n=0
for p in glob.glob(root+'/subagents/**/*.jsonl',recursive=True):
    with open(p,encoding='utf-8',errors='replace') as f:
        for i,l in enumerate(f):
            for m in re.finditer(pat,l):
                s=l[max(0,m.start()-w):m.end()+w].replace('\\n',' / ').replace('\\"','"')
                print(p[-24:-6],i,s,'\n'); n+=1
                if n>=mx: sys.exit()
