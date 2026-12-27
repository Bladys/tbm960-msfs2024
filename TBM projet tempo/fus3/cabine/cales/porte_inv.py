"""inversion des photos laterales calees (ho_cabine, dh_cabine...) : pixel de la vue (largeur 1200) -> rayon dans H"""
import sys, json, math
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src")
import numpy as np, surface_fuselage as S, cotes_fuselage as F
PH=json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src/photos_fus.json",encoding="utf8"))
def cam(vue): q=PH["vues"][vue]; return q,PH["cameras"][q["photo"]]
def projette(vue,P):
    q,c=cam(vue); R=np.array(c["R"]); X=(np.atleast_2d(np.asarray(P,float))-np.array(c["pos"]))@R.T; u=c["w"]/2+c["f"]*X[:,0]/X[:,2]; v=c["h"]/2+c["f"]*X[:,1]/X[:,2]; k=q["w"]/1200; return np.stack([(u-q["x0"])/k,(v-q["y0"])/k],1)
def rayon(vue,p):
    q,c=cam(vue); R=np.array(c["R"]); k=q["w"]/1200; u=q["x0"]+k*p[0]; v=q["y0"]+k*p[1]; d=np.array([(u-c["w"]/2)/c["f"],(v-c["h"]/2)/c["f"],1.0])@R; return np.array(c["pos"]),d/np.linalg.norm(d)
def en_x(vue,p,x): O,d=rayon(vue,p); return O+(x-O[0])/d[0]*d
if __name__=="__main__":
    np.set_printoptions(precision=2,suppress=True)
    for v in ("ho_cabine","dh_cabine"):
        q,c=cam(v); print(v,"oeil",np.array(c["pos"]),"f",round(c["f"]),"px vue par po a la porte",np.linalg.norm(projette(v,[24,10,-215])-projette(v,[24,10,-216])),"au fond",np.linalg.norm(projette(v,[-23,10,-215])-projette(v,[-23,10,-216])))
        for n in ("R3","R4"):
            a,y=F._HD[n]; C=F._incline((a,y),F._HUBLOT); P=[np.asarray(S.flanc(np.array([yy]),np.array([aa]),-1,-2.0))[0] for aa,yy in C]; print(" ",n,projette(v,P).tolist())
