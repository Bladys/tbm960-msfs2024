import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
M=Modele().geo()
d=np.array((.15,.75,.6)); d/=np.linalg.norm(d); r=np.cross((0,1,0),d); r/=np.linalg.norm(r); u=np.cross(d,r); c=np.array((50,28,-358.0))+(500-650)*44/1300*r+(455-445)*44/1300*u
v=Vue(M,tuple(c),(.15,.75,.6),9,soleil=(-.75,.6,.35),ss=1,largeur=1000); v.rend("u_marque_plan"); v.quoi([(500,350),(480,330),(520,370),(440,300),(560,400),(500,250),(500,450)])
