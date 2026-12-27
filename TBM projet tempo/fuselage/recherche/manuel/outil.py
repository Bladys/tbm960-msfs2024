import re,sys
T=open(r'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim_txt.txt',encoding='utf-8',errors='replace').read()
parts=re.split(r'(?m)^===== pdf page (\d+) =====.*$',T)
P={int(parts[i]):parts[i+1] for i in range(1,len(parts)-1,2)}
def page(n):
    return P[n]
def search(rx,ctx=0,flags=re.I):
    r=re.compile(rx,flags)
    for n in sorted(P):
        L=[l for l in P[n].split('\n')]
        for i,l in enumerate(L):
            if r.search(l):
                a=max(0,i-ctx); b=min(len(L),i+ctx+1)
                s=' | '.join(x.strip() for x in L[a:b] if x.strip())
                print(f'p{n}: {s}')
if __name__=='__main__':
    if sys.argv[1]=='p':
        for a in sys.argv[2:]:
            if '-' in a:
                x,y=map(int,a.split('-'))
            else: x=y=int(a)
            for n in range(x,y+1):
                print(f'##### PDF {n} #####')
                L=[l.rstrip() for l in P[n].split('\n')]
                print('\n'.join(l for l in L if l.strip()))
    elif sys.argv[1]=='s':
        search(sys.argv[2], int(sys.argv[3]) if len(sys.argv)>3 else 0)
