# sur quel angle le jeu lit-il *_scaling_table ? Preuve par la profondeur (table adoucie, maxangle_scalar .57, elasticite 1 sous 30 lb/pi2) dans nos vols
import sys,glob,warnings,numpy as np; warnings.filterwarnings("ignore"); sys.path.insert(0,"enregistreur"); import analyse_sol as a
X=[0,.0785,.175,.35,.5236,.785]; Y=[.70,.74,.82,.93,1,1]
for f in ("vol_Rays_Reglage_R4_171908.csv","vol_Rays_Reglage_R4_170920.csv"):
    av,d=a.lit("enregistreur/essais_jeu/"+f); q=(d["ias"]/17.19)**2; m=d["manche_y"]; e=d["prof"]; print(f,"manche %.2f..%.2f prof %.1f..%.1f"%(np.nanmin(m),np.nanmax(m),np.nanmin(e),np.nanmax(e)))
    ds=np.abs(np.gradient(m)); k=(q<28)&(ds<1e-3)&(np.abs(m)>.05); s=np.sign(np.nanmedian(e[k]*m[k]))
    for lo in np.arange(.05,1.0,.1):
        for sg,lim in ((1,30.),(-1,10.)):
            j=k&(m*sg>=lo)&(m*sg<lo+.1)
            if j.sum()<15: continue
            mm=np.median(np.abs(m[j])); ee=np.median(np.abs(e[j])); 
            for L in (30.,10.):
                r=np.radians(L*mm); print("   manche %+.2f  prof %.2f deg ; limite %2.0f : facteur mesure %.3f | indice angle brut %.3f | apres x0,57 %.3f  (n=%d)"%(sg*mm,ee,L,ee/(L*mm),np.interp(r,X,Y),np.interp(r*.57,X,Y),j.sum())) if .5<ee/(L*mm)<1.15 else None
