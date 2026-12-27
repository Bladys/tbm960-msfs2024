"""vis de la glace droite du source en cours, sans Blender : ecrit leur place dans vis_h.json"""
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/vitrage/visr.py",encoding="utf8").read().split("if __name__")[0])
import textwrap
src=open(V+"dev/partie3.py",encoding="utf8").read(); a=src.index("    LD = T.longueur(T.serre(c, .2, .2))"); b=src.index('    L.append(dict(p=seme(k, np.r_[r1, haut, ar1, ar2]')
e=dict(ns); k,c=F.contour("vitre_droite"); f=src.index("def _origine_droite"); exec(src[f:src.index("\n\n\n",f)],e); e.update(k=k,c=c); exec(textwrap.dedent(src[a:b]),e); Q=np.r_[e["r1"],e["haut"],e["ar1"],e["ar2"]]; P_=k.point(Q); print(len(P_)); c=T.serre(T.direct(c),.1,.1); X=k.point(c)
J_=np.concatenate([K0.point(T.au_long(cc,np.arange(0,T.longueur(cc,False)[-1],.05),False)) for cc,l,_ in ns["joints_cadre"]()])
for q,r in zip(Q,P_): print("carte (%.2f %.2f) H (%.2f %.2f %.2f) verre %.2f joint %.2f"%(*q,*r,np.linalg.norm(X-r,axis=1).min(),np.linalg.norm(J_-r,axis=1).min()))
A=json.load(open(V+"vis_h.json")); json.dump(A[:150]+P_.round(3).tolist()+A[-36:],open(V+"vis_h.json","w"))
