# ecrit la liste des vues pour vue_photo.py : python prepare_vues.py <sortie.json> <dossier images> cle:nom:x0,y0,x1,y1[:n] ...
import sys, json; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_nez/helice")
from cote import *
import cotes as K
L=[]
SOL=dict(n330kt=(-.35,.8,.5),fhahf554=(-.5,.7,.5),fhahf651=(-.5,.7,.5),oeemh=(-.3,.8,.5),n960dh=(-.4,.7,.6),n961pg=(-.3,.8,.5))
for a in sys.argv[3:]:
    q=a.split(":"); k,nom=q[0],q[1]; bo=[int(x) for x in q[2].split(",")]; n=int(q[3]) if len(q)>3 else 3000
    C=cam_hel(k); az,el,r,d=reglage(C["pos"],(0,0,0),n,n); V=vcam(az,el,r,(0,0,0),n,n)
    L.append(dict(cle=k,nom=nom,o=[float(x) for x in V["o"]],B=[[float(x) for x in l] for l in V["B"]],f=float(V["f"]),n=n,boite=bo,b=POSE[k][1],tourne=POSE[k][0]-K.THETA_PALES[0],soleil=SOL.get(k,(.5,.75,.5)),sortie=sys.argv[2]+"/"+nom+"_nv.png"))
    redresse(k,V,bo,1.0,C).save(sys.argv[2]+"/"+nom+"_ph.png")
json.dump(L,open(sys.argv[1],"w")); print(len(L),"vues")
