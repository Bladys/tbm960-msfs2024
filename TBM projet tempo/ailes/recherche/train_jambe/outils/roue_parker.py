# Cotes relatives de la roue Parker 40-489 lues sur l'eclate vectoriel (catalogue AWBPC0001-25, p. 5-86)
# vue isometrique : un cercle normal a l'axe devient une ellipse 0,577 ; on redresse puis on ajuste un cercle sur chaque trait continu
import warnings; warnings.filterwarnings('ignore')
import pymupdf as fitz, numpy as np
np.set_printoptions(suppress=True,precision=3,linewidth=170)
T='C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/tool-results/webfetch-1797924992318-5a0vvu.pdf'
PX=612/1445.
def segments(p,box):
    b=np.array(box)*PX; S=[]
    for g in fitz.open(T)[p-1].get_drawings():
        r=g['rect']
        if r.x1<b[0] or r.x0>b[2] or r.y1<b[1] or r.y0>b[3]: continue
        for it in g['items']:
            if it[0]=='l': S.append([np.array(it[1]),np.array(it[2])])
            elif it[0]=='c':
                a,b1,b2,c=[np.array(v) for v in it[1:5]]; t=np.linspace(0,1,6)[:,None]
                S.append(list((1-t)**3*a+3*(1-t)**2*t*b1+3*(1-t)*t*t*b2+t**3*c))
    return S
def chaines(S,tol=.03):
    # relie bout a bout les segments dont les extremites coincident et dont la direction est continue
    cle=lambda q:(int(round(q[0]/tol)),int(round(q[1]/tol)))
    d={}
    for i,s in enumerate(S):
        for e in (0,-1): d.setdefault(cle(s[e]),[]).append((i,e))
    libre=[True]*len(S); C=[]
    def voisins(q):
        k=cle(q); return [w for dx in(-1,0,1) for dy in(-1,0,1) for w in d.get((k[0]+dx,k[1]+dy),[])]
    for i in range(len(S)):
        if not libre[i]: continue
        libre[i]=False; ch=list(S[i])
        for bout in (1,0):
            while True:
                q=ch[-1] if bout else ch[0]; q2=ch[-2] if bout else ch[1]; dq=q-q2; n=np.hypot(*dq)
                best=None
                for j,e in voisins(q):
                    if not libre[j]: continue
                    s=S[j] if e==0 else S[j][::-1]; ds=s[1]-s[0]; m=np.hypot(*ds)
                    if n<1e-9 or m<1e-9: co=1
                    else: co=(dq@ds)/n/m
                    if co>.9 and (best is None or co>best[0]): best=(co,j,s)
                if best is None: break
                libre[best[1]]=False
                ch=ch+list(best[2][1:]) if bout else list(best[2][1:][::-1])+ch
        C.append(np.array(ch))
    return C
def redresse(P,ang=30.,k=np.tan(np.radians(30))):
    a=np.radians(ang); ax=np.array([np.cos(a),-np.sin(a)]); n=np.array([np.sin(a),np.cos(a)]); return P@n,(P@ax)/k
def cercle(x,y):
    A=np.c_[2*x,2*y,np.ones(len(x))]; c,*_=np.linalg.lstsq(A,x*x+y*y,rcond=None); r=np.sqrt(max(c[2]+c[0]**2+c[1]**2,0)); return c[0],c[1],r,np.sqrt(np.mean((np.hypot(x-c[0],y-c[1])-r)**2))
def analyse(nom,p,box,ang=30.):
    C=chaines(segments(p,box)); out=[]
    for c in C:
        if len(c)<6: continue
        s=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]
        if s[-1]<4: continue
        t=np.linspace(0,s[-1],max(12,int(s[-1]/.6))); P=np.c_[np.interp(t,s,c[:,0]),np.interp(t,s,c[:,1])]
        u,v=redresse(P,ang); a,b,r,e=cercle(u,v)
        arc=s[-1]
        out.append((r,a,b,e,arc))
    return out
if __name__=='__main__':
    Z={'40-489 exterieure':(264,(695,620,912,860)),'40-489 interieure':(264,(350,832,560,1070)),'40-434 exterieure':(264,(655,265,865,505)),'40-434 interieure':(264,(345,455,555,695))}
    for nom,(p,b) in Z.items():
        o=analyse(nom,p,b); o=[q for q in o if q[3]<.25 and q[4]>9 and 3<q[0]<70]; o.sort(key=lambda q:-q[0])
        print('==',nom,len(o),'traits circulaires : R, centre u, centre v, ecart, longueur')
        for q in o[:46]: print('   R %6.2f  u %7.2f  v %7.2f  ecart %.2f  long %.0f'%q)
