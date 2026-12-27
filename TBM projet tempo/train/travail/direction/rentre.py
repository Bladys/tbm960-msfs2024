import sys; sys.dont_write_bytecode=True; sys.path.insert(0,r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, math
import cotes_train as K
np.set_printoptions(precision=3,suppress=True)
M=K.etat(0,None,0,0)
p=lambda X,Y,Z,g="TOURNANT":K._pt(M[g],K.t(X,Y,Z))
for Z in (.57,.82,.87,.93,1.12):
    for Y in (29.97,30.22,30.35): print("bras Z",Z,"Y",Y,p(3.3,Y,Z))
print("oreille bas",p(4.9,29.0,-.24),p(4.9,29.0,.0),p(4.9,29.0,.2),p(4.9,29.0,-.5))
print("boulon butee tete",p(4.9,29.4,-.9), p(4.9,29.4,.4))
print("shimmy fixe haut",p(2.15,30.95,1.95),"mobile haut",p(-2.2,30.95,1.55))
print("PATTE_RECENTRAGE",K.PATTE_RECENTRAGE, "T:",K.h(4,*K.PATTE_RECENTRAGE["coude"]),K.h(4,*K.PATTE_RECENTRAGE["pointe"]))
# bielle de liaison et arbres en T
print("liaison H",K.bout_liaison(1),K.bout_liaison(-1))
# distance des pieces au pivot dans le plan YZ (T)
for n,(Y,Z) in dict(came_av=(30.22,.93),came_ar=(30.22,-2.12),oreille=(29.0,-.24),shimmy_f=(30.95,1.95+.35),shimmy_m=(30.95,1.55+.35)).items(): print(n,"r au pivot",math.hypot(Y-27.3,Z-1.75))
print("bielle au pivot",math.hypot(25.55-27.3,3.75-1.75))
