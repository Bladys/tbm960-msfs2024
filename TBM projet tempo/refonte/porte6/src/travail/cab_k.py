import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src"); import peau as K, numpy as np
for n in ("cabine_haut_g","cabine_haut_d","cabine_bas_g","cabine_bas_ar_g","cabine_bas_d","plafond_cabine","issue"):
    c,t=K.decoupe(n); print(n,"L %.0f mm"%c.longueur_mm,"a %.1f %.1f"%(c.q[:,1].min(),c.q[:,1].max()),"s %.1f %.1f"%(c.q[:,0].min(),c.q[:,0].max()),"trous",[x.nom for x in t]); P=K.point(c.q); print("   y %.1f..%.1f |x| %.1f..%.1f"%(P[:,1].min(),P[:,1].max(),abs(P[:,0]).min(),abs(P[:,0]).max()))
for h in ("F1","F2","R1","R2","R3","R4"):
    c,v=K.C(h),K.verre(h); l=c.stations(20); d=v.proche(c.a(l))[1]; e=K.epaisseur(c.a(l)); print(h,"L %.0f"%c.longueur_mm,"ecart verre %.1f..%.1f"%(d.min(),d.max()),"S-peau %.1f..%.1f mm"%(e.min(),e.max()), "centre", v.q.mean(0).round(1))
print("arche",K.C("arche").q[[0,-1]],"montant",K.C("montant_arriere_g").q[[0,-1]],"bas",K.C("bas_paroi_g").q[[0,-1]], K.point(K.C("bas_paroi_g").q[::40])[:,1].round(1))
