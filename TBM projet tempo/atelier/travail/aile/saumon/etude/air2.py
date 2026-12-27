# le phare et la fenetre dans la photo aerienne : place laterale
import sys, io, contextlib
src=open(sys.argv[2]+"/focale.py",encoding="utf-8").read(); src=src[:src.index("for ff in (1500")]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
fA,CA=CAM["A"]; print("centre camera aerienne",np.round(CA,1),"direction",np.round((np.array([239,3.9,-137])-CA)/np.linalg.norm(np.array([239,3.9,-137])-CA),3))
print("bouts mesures 2255.3 et 2281.7 (px)")
for x,a,l in ((238.2,-137.0,6),(236.66,-138.37,.8),(236.37,-138.59,-.2),(237.07,-137.87,4.5),(239.1,-136.6,6),(239.1,-137.5,1),(238.5,-138,1)):
    R=Rphare(rad(l),rad(-2.5),rad(6.7)); o=np.array([x,3.87,a]); print((x,a,l),"bouts",np.round(fA(np.array([[-L,0,0],[L,0,0]])@R.T+o),1).tolist(),"marge %.2f"%prof(coins@R.T+o).max())
F=fA(F3); print("fenetre dans l'air : x px",F[:,0].min().round(1),F[:,0].max().round(1),"y",F[:,1].min().round(1),F[:,1].max().round(1)); C_=fA(C3); print("couverture",C_[:,0].min().round(1),C_[:,0].max().round(1))
print("px/in lateral",(fA(np.array([[240,3.9,-137.]]))-fA(np.array([[239,3.9,-137.]]))).round(2),"px/in a",(fA(np.array([[239,3.9,-136.]]))-fA(np.array([[239,3.9,-137.]]))).round(2),"px/in y",(fA(np.array([[239,4.9,-137.]]))-fA(np.array([[239,3.9,-137.]]))).round(2))
