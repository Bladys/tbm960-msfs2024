import sys, json, math
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src")
import numpy as np, surface_fuselage as S, cotes_fuselage as F
PH=json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src/photos_fus.json",encoding="utf8"))
def projette(vue,P):
    """points H -> pixels de l'image de vue (largeur 1200)."""
    q=PH["vues"][vue]; c=PH["cameras"][q["photo"]]; R=np.array(c["R"]); X=(np.asarray(P,float)-np.array(c["pos"]))@R.T; u=c["w"]/2+c["f"]*X[:,0]/X[:,2]; v=c["h"]/2+c["f"]*X[:,1]/X[:,2]; k=q["w"]/1200; return np.stack([(u-q["x0"])/k,(v-q["y0"])/k],1)
if __name__=="__main__":
    for v in ("ho_cabine","dh_cabine","ho_pilote","dh_pilote"):
        for y in (9.5,10.5,11.6,12.5):
            print(v,y,np.round(projette(v,S.flanc(np.full(4,y),np.array([-130.,-150,-200,-215]) if "pilote" in v else np.array([-198.,-203,-208,-213]),-1,-2.6)),0).tolist())
