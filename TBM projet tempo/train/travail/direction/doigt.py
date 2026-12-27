"""Position reelle du doigt de l'amortisseur : empreinte de la plaque sur la came (steer1_01) et geometrie de la plaque (shimmy_01, vue de dessous)."""
import sys, io, contextlib
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction")
import numpy as np, math
from scipy.optimize import least_squares
with contextlib.redirect_stdout(io.StringIO()):
    import came_mesure as C
f=C.f; np.set_printoptions(precision=3,suppress=True,linewidth=170)
d=lambda a,b: float(np.linalg.norm(f([a])[0]-f([b])[0]))
print("trous", f([(298.7,413.3),(331.5,453.7),(615.7,420.5),(512.5,222.7)]))
print("diam h1 x",d((283,413),(314,413)),"y",d((298.5,398),(298.5,427)),"h2 x",d((315.5,453),(347,453)),"y",d((331,439),(331,467.5)))
print("diam h3 x",d((498.5,221),(526.5,221)),"y",d((512,208.5),(512,237)),"h4 x",d((601,419),(628.7,419)),"y",d((615,407),(615,433)))
print("marque de rondelle h4",d((592,418),(640,418)),"h3",d((490,222),(537,222)))
# contour de l'empreinte
E=[(277,398),(270,409),(271,420),(285,391),(292,387.5),(300,381),(310,372),(320,363),(327,358),(334,354),(341,352.5)]
q=f(E); print("empreinte",np.c_[np.array(E),q,np.hypot(*q.T)])
bas=[(305,480),(315,485),(325,482.5),(333,483),(342,481.5),(350,476.5),(357,466),(360,455)]
q2=f(bas); print("empreinte bas",np.c_[np.array(bas),q2])
# droite entre les coins
A=f([(292,387.5),(300,381),(310,372),(320,363)]); c=A.mean(0); u=np.linalg.svd(A-c)[2][0]; n=np.array([-u[1],u[0]]); h1=f([(298.7,413.3)])[0]; print("droite",c,u,"distance de h1 a la droite",abs((h1-c)@n), "ecarts",(A-c)@n)
H1,H2=np.array([-1.751,.689]),np.array([-1.351,1.090])
