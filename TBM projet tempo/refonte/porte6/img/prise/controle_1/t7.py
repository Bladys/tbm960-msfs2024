from m import *
import sys
sys.path.insert(0,T+"refonte/porte6/src"); import peau as K
o=a["PP_GARNITURE_HAUT"]; P,F=weld(o["V"],o["F"]); N,A,C=fn(P,F); R=pickle.load(open(D+"reg.pkl","rb"))
l,d,e,isc=R["l"],R["d"],R["e"],R["isc"]; qc,_=K.vers_carte(C/25.4); Sn=K.normale(qc); ang=np.degrees(np.arccos(np.clip((N*Sn).sum(1),-1,1)))
s=(l>320)&(l<510)&(~isc)&((N*Sn).sum(1)>.5)&(np.abs(d)<90)&(A>.05)
print("d(mm du bord de glace; <0 vers la glace) : angle normale/S, e")
for lo in range(-50,70,6):
    t=s&(d>=lo)&(d<lo+6)
    if t.any(): print("%4d..%4d n %3d angle med %.2f p90 %.2f max %.1f | e %.2f..%.2f"%(lo,lo+6,t.sum(),np.median(ang[t]),np.percentile(ang[t],90),ang[t].max(),e[t].min(),e[t].max()))
t=(l>510)&(l<532)&(d>45)&(d<65); print("zone plis 90deg: bbox",np.round(C[t].min(0)),np.round(C[t].max(0)),"e",np.round(e[t].min(),1),np.round(e[t].max(),1),"mat",set(o["mi"][i] for i in np.where(t)[0]))
