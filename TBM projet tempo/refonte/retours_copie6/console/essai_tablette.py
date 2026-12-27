import os,sys; os.environ["TBM960_COPIE"]="final"; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"cockpit_d/integration/outils"]
import numpy as np, tablette as TB, gltf_ecrit, repere as R
D=T+"refonte/retours_copie6/console/essai/tab"
print("planche actuelle : casier ouvert ?", TB.casier_ouvert()); B=R.PLANS["bandeau"]; q=np.array([[200.,-10,-100]]); print("aller-retour p/uv", B.uv(np.array([B.p(*q[0])])))
TB.casier_ouvert=lambda: True; TB.DECALE=TB.DECALE*0
print(TB.monte([D],D+"/tampon"),"niveaux")
for l in range(4):
    f=D+"/TBM960_TABLETTE_LOD%d.gltf"%l
    if not os.path.exists(f): continue
    d=gltf_ecrit.Doc(f); lo=[];n={x["name"]:x for x in d.j["nodes"]}; x=n["TAB_LOGEMENT"]
    for p in d.j["meshes"][x["mesh"]]["primitives"]:
        V=np.asarray(d.D[p["attributes"]["POSITION"]],float)+x["translation"]; I=np.asarray(d.D[p["indices"]]).ravel().astype(int); u=B.uv(V[np.unique(I)]/.0254); a=d.j["accessors"][p["attributes"]["POSITION"]]; print(l,"uvn mini",u.min(0).round(1),"maxi",u.max(0).round(1),"sommets",len(u), "bornes ecrites justes",np.allclose(a["min"],(V-x["translation"]).min(0),atol=1e-5))
