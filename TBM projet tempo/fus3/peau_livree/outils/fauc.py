import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/peau_livree/outils")
from camp import *
np.set_printoptions(precision=2,suppress=True,linewidth=200)
print("croisement et bande, F-HAHF 554")
ar=[(2363,1282.8),(2370,1283.6),(2385,1285.6),(2400,1287.7),(2420,1290.3),(2440,1292.9),(2455,1294.9),(2464,1296.3)]
av=[(2366,1285.3),(2374,1288.6),(2382,1292.6),(2390,1297.0),(2398,1301.8),(2404,1305.8),(2407,1308.0)]
print("bord arriere\n",sur_peau("fhahf554",ar)); print("bord avant\n",sur_peau("fhahf554",av))
# filets de la faucille : bord haut (arriere) et bord bas, limites du ROUGE
print("rouge haut\n",sur_peau("fhahf554",[(2285,1241.5),(2300,1248.5),(2320,1259.5),(2338,1269.8),(2350,1276.5),(2354,1279.3)])); print("rouge bas\n",sur_peau("fhahf554",[(2272,1257.5),(2290,1264),(2310,1270),(2330,1275),(2345,1278.2),(2354,1279.8)]))
print("silhouette", [ (a, float(S.VENTRE(a))) for a in (-235,-240,-245,-250,-255,-260)])
