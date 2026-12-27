import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/src")
import numpy as np, os
os.environ["PP"]="cadre"
import file_attente
import pieces_fus_porte_pilote as Q
from pieces_fus_porte_pilote import *
np.set_printoptions(precision=3,suppress=True)
for n,s in zip(("PP_PENE_HAUT","PP_PENE_AV"),S_RECEPT):
    v=MV.PENES[n]; M=rep_chant(s,-1.92,.10)@RX; Mi=np.linalg.inv(M)
    for nm,k in (("bout",v["bout"]),("coude",v["coude"]),("pivot",v["pivot"])): print(n,nm,(Mi@rep_pene(n)@[k[0],v["y"],k[1],1])[:3])
    print("  section", habit(np.array([s]))[0].tolist())
print("S_CH",S_CH)
for n in TR.CHARNIERES:
    M=charn(n); k_=(z_peau(M,.6,.5)-z_peau(M,.6,-.5)); Mi=np.linalg.inv(M); c=S_CH[0 if n=="HAUTE" else 1]
    for e in (0,.012,.035):
        P=K.point(au(c+np.linspace(-.8,.8,5),e)[0]); print(n,"e",e,(P@Mi[:3,:3].T+Mi[:3,3]))
    print(n,"k",k_,"z peau",[round(z_peau(M,p,0),3) for p in (-1.4,-.9,-.5,0,.5,1,1.5)],[round(z_peau(M,0,t),3) for t in (-.56,0,.56)])
    print("  vis", [((Mi@np.r_[K.point(ay([(a,y)]))[0],1])[:2]) for y,a in TR.CHARNIERES[n][3]])
A,B_=MV.CORDON; P1=F.matrice(*F.AXES["PORTE_PILOTE"]); print("cordon A",A,"B",B_,"B ouvert",F.applique(P1,B_[None])[0])
for nm,p in (("A",A),("B",B_)): q=K.de_points(p[None]); r=REL(p[None]); print(nm,"d",r[2],"e",r[3],"s",abscisse(p)[0])
for y in (1.45,1.64,2.35): s=s_y(y,False); print("y",y,"s",s,"sect",habit(np.array([s]))[0].tolist())
import finitions
for f in ("gris_boitier","phare_fond","phare_optique","phare_corps","cadmium_jaune","or_anodise","diode_blanche","chrome","tole_polie","garniture_claire","noir_mat","verre_feu","cadre_porte_gris","visserie","peinture_noire","gris_acier","alu_brosse","vis_peinte","gaine_verte","joint_blanc","plastique_gris"):
    print(f, finitions.FINITIONS.get(f) if hasattr(finitions,"FINITIONS") else [getattr(finitions,k).get(f) for k in dir(finitions) if isinstance(getattr(finitions,k),dict) and f in getattr(finitions,k)])
