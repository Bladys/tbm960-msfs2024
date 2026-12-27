# usage: pages.py debut [fin] : affiche les pages pdf demandees du texte du PIM
import sys,re
p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim_txt.txt"
t=open(p,encoding="utf8",errors="replace").read()
parts=re.split(r"===== pdf page (\d+) =====",t)
pages={int(parts[i]):parts[i+1] for i in range(1,len(parts),2)}
if len(sys.argv)>1 and sys.argv[1]=="grep":
    pat=re.compile(sys.argv[2],re.I)
    ctx=int(sys.argv[3]) if len(sys.argv)>3 else 0
    for n,x in pages.items():
        L=[l for l in x.split("\n")]
        for i,l in enumerate(L):
            if pat.search(l):
                seg=" | ".join(s.strip() for s in L[max(0,i-ctx):i+ctx+1] if s.strip())
                print(f"p{n}: {seg}")
else:
    a=int(sys.argv[1]); b=int(sys.argv[2]) if len(sys.argv)>2 else a
    for n in range(a,b+1):
        if n in pages:
            x="\n".join(l.rstrip() for l in pages[n].split("\n") if l.strip())
            print(f"##### PDF {n} #####\n{x}")
