# joint les morceaux de traits qui se suivent, puis imprime chaque chaine (page 980)
import sys,warnings
warnings.filterwarnings('ignore')
from vect980 import paths
def chains(page,clip,tol=0.12):
    segs=[(round(w or 0,2),f,list(s)) for t,w,c,f,s in paths(page,clip)]
    done=[]
    used=[False]*len(segs)
    def near(a,b): return abs(a[0]-b[0])<tol and abs(a[1]-b[1])<tol
    for i,(w,f,s) in enumerate(segs):
        if used[i]: continue
        used[i]=True; cur=list(s); grow=True
        while grow:
            grow=False
            for j,(w2,f2,s2) in enumerate(segs):
                if used[j] or w2!=w: continue
                if near(cur[-1],s2[0]): cur+=s2[1:]
                elif near(cur[-1],s2[-1]): cur+=s2[::-1][1:]
                elif near(cur[0],s2[-1]): cur=s2[:-1]+cur
                elif near(cur[0],s2[0]): cur=s2[::-1][:-1]+cur
                else: continue
                used[j]=True; grow=True
        done.append((w,f,cur))
    return done
if __name__=='__main__':
    page=int(sys.argv[1]); clip=[float(v) for v in sys.argv[2].split(',')]; mn=float(sys.argv[3]) if len(sys.argv)>3 else 2
    k=int(sys.argv[4]) if len(sys.argv)>4 else 14
    for w,f,s in sorted(chains(page,clip),key=lambda a:min(p[0] for p in a[2])):
        xs=[p[0] for p in s]; ys=[p[1] for p in s]
        if max(max(xs)-min(xs),max(ys)-min(ys))<mn: continue
        st=s if len(s)<=k else [s[round(i*(len(s)-1)/(k-1))] for i in range(k)]
        print(w,'F' if f else '-',[round(v,1) for v in (min(xs),min(ys),max(xs),max(ys))],len(s),' '.join(f'{a:.1f},{b:.1f}' for a,b in st))
