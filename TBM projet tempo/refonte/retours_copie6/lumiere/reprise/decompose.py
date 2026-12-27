# decompose.py [zones] : pour chaque joint, profil de chaque terme : lumiere brute V/r, puis facteur lisse, contact du poste Q, ombre propre, resultat
import sys; sys.path[:0]=["refonte/retours_copie6/lumiere/reprise","cockpit_d/socle","refonte/porte6/src"]; import joint_fin as J, ensemble as EN, ensemble_fus as EF, numpy as np
L=J.L; EN.SORT=L+"ens_poste"; r=EN.reference(); G=J.geo(); E=np.load(L+"ens/fus_C.npz"); C="CKP_COQUE_COMP.png"; K="TBM960_CABINE_PAROIS_COMP.png"; V=np.load(L+"ens_poste/coque.npy").astype(float); f=lambda v:np.clip(np.clip(v/r,0,1)**.75,.16,1)
T=dict(brut=(V/r,E["V"].astype(float)/r),facteur=(EN.facteur("coque",4096),f(EN.lisse(np.where(E["C"],E["V"].astype(np.float32),0),E["C"].astype(np.float32),2.))),Q=(np.ones((8,8)),E["Q"].astype(float)),propre=(np.asarray(J.Image.open("cockpit_d/zones/coque/sortie/texture/"+C).convert("RGB"))[...,0]/255.,np.asarray(J.Image.open(L+"essai/soir/"+K).convert("RGB"))[...,0]/255.))
A={k:J.lit(G,{C:a,K:b}) for k,(a,b) in T.items()}; A["fini"]=J.lit(G,"final6")
for q in G["Q"]:
    if q[0] not in sys.argv[1].split(","): continue
    print("%-10s x %5.1f y %5.1f a %6.1f"%(q[0],*(q[1]/.0254)))
    for k,a in A.items(): print("   %-8s poste %s | cabine %s"%(k,J.prof(a,q,1),J.prof(a,q,-1)))
