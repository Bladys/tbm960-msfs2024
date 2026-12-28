# sens de la lumiere de la photo : la rampe et la levre en plein soleil, la plaque et le pan a l'ombre
import sys, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]
import pieces6_prise as PR; S=PR.Creux(1); tz=np.arange(-40,160,1.); P=S.rangs(tz)[0]
def nor(j,t): i=np.argmin(abs(tz-t)); n=np.cross(P[j+1,i]-P[j,i],P[j,i+1]-P[j,i]); n/=np.linalg.norm(n); return n
ref=S.nu(np.array([60.]),np.array([20.]))[1][0]; f=lambda n:n*np.sign(n@ref) 
for nom,j,t in (("rampe",11,-4),("plaque",11,60),("pan",1,60),("levre",18,60),("bas",20,115)): print(nom,f(nor(j,t)).round(2))
