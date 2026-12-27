import fitz,sys,warnings
warnings.filterwarnings('ignore')
d=fitz.open(r'C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/tool-results/webfetch-1797937428221-go7cm9.pdf')
def bez(p0,p1,p2,p3,n=6):
    return [((1-t)**3*p0.x+3*(1-t)**2*t*p1.x+3*(1-t)*t*t*p2.x+t**3*p3.x,(1-t)**3*p0.y+3*(1-t)**2*t*p1.y+3*(1-t)*t*t*p2.y+t**3*p3.y) for t in [i/n for i in range(1,n+1)]]
def paths(page,clip=None):
    out=[]
    for g in d[page-1].get_drawings():
        cur=[]; subs=[]
        for it in g['items']:
            if it[0]=='l': a,b=it[1],it[2]; seg=[(b.x,b.y)]; st=(a.x,a.y)
            elif it[0]=='c': st=(it[1].x,it[1].y); seg=bez(*it[1:5])
            elif it[0]=='re': r=it[1]; subs.append([(r.x0,r.y0),(r.x1,r.y0),(r.x1,r.y1),(r.x0,r.y1),(r.x0,r.y0)]); continue
            elif it[0]=='qu': q=it[1]; subs.append([(q.ul.x,q.ul.y),(q.ur.x,q.ur.y),(q.lr.x,q.lr.y),(q.ll.x,q.ll.y),(q.ul.x,q.ul.y)]); continue
            if cur and abs(cur[-1][0]-st[0])<.02 and abs(cur[-1][1]-st[1])<.02: cur+=seg
            else:
                if cur: subs.append(cur)
                cur=[st]+seg
        if cur: subs.append(cur)
        for s in subs:
            xs=[p[0] for p in s]; ys=[p[1] for p in s]
            if clip and (max(xs)<clip[0] or min(xs)>clip[2] or max(ys)<clip[1] or min(ys)>clip[3]): continue
            out.append((g['type'],g.get('width'),g.get('color'),g.get('fill'),s))
    return out
if __name__=='__main__':
    pg=int(sys.argv[1]); clip=[float(v) for v in sys.argv[2].split(',')]; wmin=float(sys.argv[3]) if len(sys.argv)>3 else 0
    for t,w,c,f,s in paths(pg,clip):
        if (w or 0)<wmin: continue
        xs=[p[0] for p in s]; ys=[p[1] for p in s]
        st=s if len(s)<=14 else s[::max(1,len(s)//12)]+[s[-1]]
        print(t,w and round(w,2),'bb',[round(v,1) for v in (min(xs),min(ys),max(xs),max(ys))],'n',len(s),[(round(a,1),round(b,1)) for a,b in st])
