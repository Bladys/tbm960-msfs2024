import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cab_faux; from cab_faux import T
import numpy as np, time, traceback, pickle, peau as K, pieces6_cabine as C
G={}
def t(n,f):
    t0=time.time()
    try: r=f(); G[n]=r; e=np.concatenate([K.vers_carte(m.V)[1] for m,_ in r]) if "issue" in n or "haut" in n else np.zeros(1); print("%-14s %6d tri  %.1f s  e %.1f..%.1f  NaN %d"%(n,C.tri(r),time.time()-t0,e.min(),e.max(),sum(np.isnan(m.V).sum()+np.isnan(m.N).sum() for m,_ in r)),[(m.nb,f_) for m,f_ in r][:8],flush=True)
    except Exception: print(n,"ECHEC"); traceback.print_exc(limit=-3)
t("haut_g",lambda:C.geo_haut(1)); t("haut_d",lambda:C.geo_haut(-1)); t("plafond",C.geo_plafond); t("joints",C.geo_joints); t("trappe_g",lambda:C.geo_trappe(1)); t("trappe_d",lambda:C.geo_trappe(-1))
for h in C.HUBLOTS+("R2",): t("hub_"+h,lambda:C.geo_hublot(h)+C.geo_pave(h)[0]); t("vit_"+h,lambda:C.geo_vitre(h))
t("issue",C.geo_issue); t("issue_cuir",lambda:C.geo_issue_cuir("z")); t("lumieres",C.geo_lumieres)
print("baie",C._baie_issue())
Y,A=np.random.default_rng(1).uniform([-15,-243],[10,-152],(300,2)).T; print("x_paroi ecart mm",max(abs(C.x_paroi(y,a)-abs(K.point(K.flanc(np.array([y]),np.array([a]),1))[0,0])) for y,a in zip(Y,A))*25.4)
print("total",sum(C.tri(r) for r in G.values())); pickle.dump({k:[(m.V,m.N,m.F,m.UV,f) for m,f in r] for k,r in G.items()},open(T+"refonte/porte6/src/travail/cab_geo.pkl","wb"))
