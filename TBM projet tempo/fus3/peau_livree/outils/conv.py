import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/peau_livree/outils")
from camp import *
np.set_printoptions(precision=2,suppress=True,linewidth=200)
# table du contradicteur (a, y) -> x
T=[(-238.3,-16.55),(-241.8,-16.9),(-245.0,-17.4),(-251.2,-18.1),(-255.6,-18.8),(-256.3,-19.6)]; U=[(-240.7,-17.8),(-242.8,-18.9),(-245.3,-19.9),(-246.0,-20.8),(-245.7,-21.6)]
print("arriere",[(round(float(S.flanc(y,a,1)[0]),2),a) for a,y in T]); print("avant",[(round(float(S.flanc(y,a,1)[0]),2),a) for a,y in U])
print("croisement -238.4,-16.7 ->",S.flanc(-16.7,-238.4,1), "pointe rouge",S.flanc(-16.4,-238.0,1))
