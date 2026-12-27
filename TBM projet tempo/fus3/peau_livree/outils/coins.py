import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/peau_livree/outils")
from camp import *
np.set_printoptions(precision=2,suppress=True,linewidth=200)
# coins de la plaque de droite releves sur les agrandissements (pixels de la photo)
for ph,P in (("n961pg",[(1458.7,1875.7),(1481.3,1875.7),(1481.3,1893.9),(1458.7,1893.9)]),("fhahf22",[(1995.5,1876.5),(2012.5,1876.5),(2012.5,1894.5),(1996,1894.5),(2002,1896.5),(2010.5,1902.5)])):
    for p in P: print(ph,p,sur_peau(ph,[p])[0] if True else None)
for ph in ("n330kt",):
    a=proj(ph,np.array([[25.55,3.6,-74.15],[25.55,4.6,-74.15],[25.55,3.6,-75.15]])); print(ph,"px/in vertical",np.linalg.norm(a[1]-a[0]),"long",np.linalg.norm(a[2]-a[0]))
