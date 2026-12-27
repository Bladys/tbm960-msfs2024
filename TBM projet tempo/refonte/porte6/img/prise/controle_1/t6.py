from m import *
import sys
sys.path.insert(0,T+"refonte/porte6/src"); import peau as K
o=a["PP_GARNITURE_HAUT"]; P,F=weld(o["V"],o["F"]); N,A,C=fn(P,F)
cr=pickle.load(open(D+"creux.pkl","rb")); isc=np.zeros(len(F),bool); isc[cr["cf"]]=True
qc,ec=K.vers_carte(C/25.4); Sn=K.normale(qc); l,d=K.C("vitre_porte").proche(qc)
reg=(l>300)&(l<530)&(np.abs(d)<90)
cab=reg&((N*Sn).sum(1)>.7)&~isc
ang=np.degrees(np.arccos(np.clip((N*Sn).sum(1),-1,1)))
print("faces cote cabine dans la zone",cab.sum(),"e: min %.3f max %.3f"%(ec[cab].min(),ec[cab].max()))
core=cab&(np.abs(ec)<.5)
print("faces sur S (|e|<0.5):",core.sum(),"angle normale/S max %.2f deg"%ang[core].max())
# vertices
vid=np.unique(np.concatenate([F[i] for i in np.where(core)[0]])); qv,ev=K.vers_carte(P[vid]/25.4); print("sommets face cabine e min %.3f max %.3f"%(ev.min(),ev.max()))
# faces cote cabine hors de S : ou ?
off=cab&(np.abs(ec)>=.5); print("faces tournees cabine mais hors S:",off.sum(), "e",np.round(np.percentile(ec[off],[0,50,100]),1) if off.any() else "", "dist verre",np.round(np.percentile(d[off],[0,50,100]),1) if off.any() else "")
# pli : angles diedres entre faces voisines
E=edges(F); res=[]
for k,x in E.items():
    if len(x)!=2: continue
    i,j=x[0][0],x[1][0]
    if not(reg[i] and reg[j]): continue
    if A[i]<.05 or A[j]<.05: continue
    t=np.degrees(np.arccos(np.clip(N[i]@N[j],-1,1))); res.append((t,i,j,k))
ts=np.array([r[0] for r in res]); print("diedres zone: n",len(ts),">10deg",(ts>10).sum(),">20deg",(ts>20).sum(),">40",(ts>40).sum(),"max",ts.max().round(1))
for t,i,j,k in sorted(res,reverse=True)[:12]:
    print("  %.1f deg creux %d%d e %.1f abscisse %.0f dverre %.1f aire %.2f %.2f"%(t,isc[i],isc[j],ec[i],l[i],d[i],A[i],A[j]))
# normales exportees vs faces (ombrage)
cn=o["cn"]
if cn is not None:
    cn_m=np.stack([cn[:,0],cn[:,2],-cn[:,1]],1)
    bad=[];
    for fi,f in enumerate(F):
        if not reg[fi] or A[fi]<.05: continue
        L=o["loops"][fi]; dv=np.degrees(np.arccos(np.clip(cn_m[L]@N[fi],-1,1))).max()
        if dv>25: bad.append((dv,fi))
    print("coins dont la normale ecarte de >25 deg de la face:",len(bad))
    for dv,fi in sorted(bad,reverse=True)[:8]: print("   %.0f deg creux %d e %.1f absc %.0f dv %.1f aire %.3f"%(dv,isc[fi],ec[fi],l[fi],d[fi],A[fi]))
# faces quasi nulles
tiny=np.where(A<.01)[0]; print("faces <0.01 mm2 :",len(tiny),"abscisses",np.round(np.percentile(l[tiny],[0,50,100])),"dans zone",int(reg[tiny].sum()))
pickle.dump(dict(reg=reg,l=l,d=d,e=ec,isc=isc),open(D+"reg.pkl","wb"))
