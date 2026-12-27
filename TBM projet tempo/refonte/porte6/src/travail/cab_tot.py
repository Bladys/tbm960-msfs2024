import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cab_faux; import numpy as np, peau as K, pieces6_cabine as C
f=lambda L:(sum(m.nb for m,_ in L),[(m.nb,a[:6]) for m,a in L])
print("haut",[C.geo_haut(c)[0][0].nb for c in (1,-1)],"plafond",f(C.geo_plafond()),"trappes",f(C.geo_trappe(1)),f(C.geo_trappe(-1))); print("joints",f(C.geo_joints())); print("issue",f(C.geo_issue()),f(C.geo_issue_cuir("c")),"lum",f(C.geo_lumieres()))
for h in C.HUBLOTS+("R2",): print(h,f(C.geo_hublot(h)),f(C.geo_pave(h)[0]),f(C.geo_vitre(h)))
