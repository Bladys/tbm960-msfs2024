import sys; sys.path.insert(0,r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction")
import numpy as np, math, io, contextlib
b=io.StringIO()
with contextlib.redirect_stdout(b):
    import came_mesure as A, came_mesure2 as B
def foc(H,c=(475,356)):
    G=np.linalg.inv(H); C=np.array([[1,0,-c[0]],[0,1,-c[1]],[0,0,1]]); G=C@G; g1,g2=G[:,0],G[:,1]
    # (g1x g2x+g1y g2y)/f2 + g1z g2z=0 ; (|g1xy|2-|g2xy|2)/f2 + g1z2-g2z2=0
    a=np.array([g1[0]*g2[0]+g1[1]*g2[1], g1[0]**2+g1[1]**2-g2[0]**2-g2[1]**2]); d=np.array([g1[2]*g2[2], g1[2]**2-g2[2]**2])
    w=-(a@d)/(a@a); return (1/w)**.5 if w>0 else None, a, d
print(foc(A.H)); print(foc(B.H))
