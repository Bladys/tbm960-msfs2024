# Lignes moyennes du dessin officiel (guide 2025, planche Sirocco) : chaque trace rempli -> squelette -> polylignes, en points PDF
import fitz, json, numpy as np, warnings; warnings.filterwarnings("ignore")
from scipy import ndimage as nd
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage"; Z=10
d=fitz.open(S+"/recherche/empennage/guide960.pdf"); D=d[7].get_drawings()
def amincit(I):
    I=np.pad(I.astype(np.uint8),1)
    while True:
        n=0
        for pas in (0,1):
            P=[np.roll(I,s,(0,1)) for s in ((1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1),(0,1),(1,1))]   # P2..P9 : haut, haut-droite, droite, ...
            B=sum(p.astype(int) for p in P); A=sum(((P[k]==0)&(P[(k+1)%8]==1)).astype(int) for k in range(8)); p2,p3,p4,p5,p6,p7,p8,p9=P
            c=(I==1)&(B>=2)&(B<=6)&(A==1)&((p2*p4*p6==0)&(p4*p6*p8==0) if pas==0 else (p2*p4*p8==0)&(p2*p6*p8==0)); I[c]=0; n+=int(c.sum())
        if not n: return I[1:-1,1:-1].astype(bool)
def polylignes(Q):
    pts=set(map(tuple,np.argwhere(Q))); V=lambda p:[(p[0]+i,p[1]+j) for i in(-1,0,1) for j in(-1,0,1) if (i or j) and (p[0]+i,p[1]+j) in pts]
    noeuds={p for p in pts if len(V(p))!=2}; L=[]; vus=set()
    def suit(a,b):
        l=[a,b]
        while b not in noeuds:
            n=[q for q in V(b) if q!=l[-2] and q not in l[-4:]]
            if not n: break
            b=n[0]; l.append(b)
            if b==a or len(l)>200000: break
        return l
    for n in noeuds:
        for q in V(n):
            if (n,q) in vus: continue
            l=suit(n,q); vus.add((l[0],l[1])); vus.add((l[-1],l[-2])); L.append(l)
    reste=pts-{p for l in L for p in l}
    while reste:
        a=next(iter(reste)); n=[q for q in V(a) if q in reste]
        if not n: reste.discard(a); continue
        noeuds={a}; l=suit(a,n[0]); L.append(l); reste-=set(l)
    return L
R={}
for i,x in enumerate(D):
    if not (12<=i<=57): continue
    r=x["rect"]; pg=fitz.open(); q=pg.new_page(width=1600,height=620); s=q.new_shape()
    for it in x["items"]:
        if it[0]=="l": s.draw_line(it[1],it[2])
        elif it[0]=="c": s.draw_bezier(*it[1:5])
        elif it[0]=="re": s.draw_rect(it[1])
        elif it[0]=="qu": s.draw_quad(it[1])
    s.finish(fill=(0,0,0),color=None,even_odd=bool(x.get("even_odd")),closePath=True); s.commit()
    c=fitz.Rect(r.x0-1,r.y0-1,r.x1+1,r.y1+1); m=q.get_pixmap(matrix=fitz.Matrix(Z,Z),clip=c,colorspace=fitz.csGRAY); A=np.frombuffer(m.samples,np.uint8).reshape(m.height,m.stride)[:,:m.width]<128
    L=[l for l in polylignes(amincit(A)) if len(l)>12]
    R[i]=[[[round((m.x+u[1]+.5)/Z,3),round((m.y+u[0]+.5)/Z,3)] for u in l] for l in L]; print(i,[round(v,1) for v in r],"polylignes",[len(l) for l in L][:14])
json.dump(R,open(S+"/vecteur/sirocco.json","w"))
