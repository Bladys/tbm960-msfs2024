import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_nez/helice")
from outils import *
for k in ("n330kt","n960dh","n961pg","fhahf651","fhahf554","oeemh"):
    C=cam(k); s=np.sign(C["pos"][0]); X=[(0,10,-4.3),(0,-10,-4.3),(s*10,0,-4.3),(0,0,21.95),(0,0,0)]
    q=proj(C,X); print(k,np.round(C["pos"],1),"haut",np.round(q[0],1),"bas",np.round(q[1],1),"proche",np.round(q[2],1),"pointe",np.round(q[3],1),"axe",np.round(q[4],1),"px/in",round(np.hypot(*(q[0]-q[1]))/20,2))
