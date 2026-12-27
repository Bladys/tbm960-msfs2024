import pickle as _p; ANN,FON,SURF=_p.load(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v4/c2/ids.pkl","rb"))
import pickle,sys,numpy as np
sys.dont_write_bytecode=True; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src")
import peau as K
D=T+"refonte/porte6/src/travail_prise/v4/c2/"
A=pickle.load(open(D+"neuf.pkl","rb"))["PP_GARNITURE_HAUT"]; tp=pickle.load(open(D+"topo.pkl","rb")); R=pickle.load(open(D+"rep.pkl","rb"))
H=lambda v: np.stack([v[:,0],v[:,2],-v[:,1]],1)/0.0254
V=H(A["v"]); t=A["t"]; C=tp["C"]; fn=tp["fn"]; area=tp["area"]; c0,ax=R["c0"],R["ax"]
cen=V[t].mean(1); q,e=K.vers_carte(cen); s=(cen-c0)@ax*25.4; d=np.linalg.norm(cen-c0,axis=1)*25.4
zone=(C==SURF)&(e<-12)&(e>-50)&(s>-100)&(s<130)&(d<135)
ang=[]
for (a,b),l in tp["E"].items():
    if len(l)!=2: continue
    f,g=l[0][0],l[1][0]
    if zone[f] and zone[g] and area[f]>1e-9 and area[g]>1e-9: ang.append(np.degrees(np.arccos(np.clip(fn[f]@fn[g],-1,1))))
ang=np.array(ang); print("bossage seul : %d aretes, angle entre faces mediane %.1f, 99e %.1f, max %.1f deg"%(len(ang),np.median(ang),np.percentile(ang,99),ang.max()))
z=np.flatnonzero(area<1e-9); print("triangles nuls %d, dont a moins de 135 mm de la prise : %d"%(len(z),(d[z]<135).sum()))
big=[]
for (a,b),l in tp["E"].items():
    if len(l)!=2: continue
    f,g=l[0][0],l[1][0]
    if zone[f] and zone[g] and area[f]>1e-9 and area[g]>1e-9:
        an=np.degrees(np.arccos(np.clip(fn[f]@fn[g],-1,1)))
        m=(V[a]+V[b])/2
        if an>12 and abs((m-c0)@ax*25.4)<50: 
            qq,ee=K.vers_carte(m[None]); big.append((round(float(-ee[0]),0),an))
import collections
h=collections.defaultdict(list)
for p,a in big: h[int(p//4*4)].append(a)
print("aretes >12 deg au milieu de la prise, par profondeur sous la face (mm) :",{k:(len(v),round(float(max(v)),1)) for k,v in sorted(h.items())})
