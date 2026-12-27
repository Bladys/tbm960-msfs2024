import sys; sys.argv = ["x"]; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas")
from t31 import *
V = Vue("6prd11_f"); lat = np.array([(4.17, -1.1), (3.95, -.87), (3.73, -.53), (3.53, -.25), (3.42, -.1)])
for p in ((546, 758), (560, 748), (580, 735), (600, 720), (625, 703)):
    print(p, " ".join("x%+.1f(%.2f,%.2f)" % (x, *V.rayon("COMPAS_BAS", *p, x, MB)[1:]) for x in (-.4, -.2, 0, .2, .4, .6, .8, 1.0)))
print("branche haute, meme etat"); 
for p in ((580, 735), (600, 720), (625, 703)): print(p, " ".join("x%+.1f(%.2f,%.2f)" % (x, *V.rayon("COMPAS_HAUT", *p, x, MH)[1:]) for x in (0, .2, .4, .6, .8, 1.0)))
