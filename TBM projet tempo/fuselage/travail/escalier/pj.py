# projections d'un point H ou d'un point du repere des jambes / montants dans les photos calees
import json, sys, numpy as np
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import mouv_fus_escalier as K, cotes_fuselage as F
C=json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/photos_fus.json",encoding="utf8"))["cameras"]
C.update(json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/escalier/n2_vues.json",encoding="utf8"))["cameras"])
def px(ph,X):
    c=C[ph]; Y=(np.atleast_2d(np.asarray(X,float))[:,:3]-np.array(c["pos"]))@np.array(c["R"]).T; u,v=Y[:,0]/Y[:,2],Y[:,1]/Y[:,2]; k=1+c.get("k1",0)*(u*u+v*v); return np.stack([c["w"]/2+c["f"]*u*k,c["h"]/2+c["f"]*v*k],1)
def jb(p,h=1.0,b=1.0): return F.applique(K.place_mp("MP_BAS",h,b)@K.MP_T@K.MP_BD,np.asarray(p,float))      # repere des jambes -> H
def mt(p,h=1.0): return F.applique(K.place_mp("MP_HAUT",h,1)@K.MP_T@K.MP_HD,np.asarray(p,float))            # repere des montants -> H
