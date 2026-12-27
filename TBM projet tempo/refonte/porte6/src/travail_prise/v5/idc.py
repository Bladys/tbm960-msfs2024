# pixels du creux vraiment vus de l'oeil du pilote, sur la garniture CONSTRUITE et tout le decor, 4x sur-echantillonne
import os; import pieces6_prise as PR; from scipy.spatial import cKDTree
O="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v5/ctl3/"; os.chdir(O); exec(open("ras.py",encoding="utf-8").read()); S=scene(); c=np.load("axes.npy")[0]; m=PR.creux(); W=m[2]+m[3]; g=cKDTree(W.V); L=[]
for o in S:
    if o["nom"]!="PP_GARNITURE_HAUT": L.append(o); continue
    p=o["v"][o["t"]]; k=np.array([g.query(p[:,i])[0] for i in range(3)]).max(0)*25.4<.02; print("faces du creux",k.sum())
    for nom,q in (("reste",~k),("CREUX",k)): L.append({**o,"nom":nom,"t":o["t"][q],"n":o["n"][q],"col":o["col"][q],"uv":o["uv"][q] if o.get("uv") is not None and len(o["uv"])==len(k) else None})
_,i,z=rend(L,OEIL,c,f=2.4,taille=(1400,1200),ids=True,ss=1); n=[o["nom"] for o in L]; print("pixels du creux vus de l'oeil du pilote :",int((i==n.index("CREUX")).sum()),"sur",i.size)
