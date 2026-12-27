from mes3 import *
print("\n\n######## corps2")
for e in ((3692, 4130), (3688, 4100), (3695, 4160)): T("flanc/chanf bas g E%s" % (e,), (2205, 3240), e)
T("flanc/chanf milieu g", (2205, 3000), (3672, 3700))
n = np.array([0, -.104, 1.]); n /= np.linalg.norm(n); p0 = [0, 0, -123.605]
print("face ar penchee, E :", dict(zip(["ch bas", "ch haut", "droite bas", "droite haut", "trappe hg", "trappe bg", "trappe hd", "trappe bd", "bague g", "bague d", "bague h", "bague b"], sur_plan("E", [(3895, 4225), (3895, 3260), (4205, 4030), (4165, 3170), (3983, 4035), (3983, 4175), (4150, 3905), (4150, 4070), (3956, 3700), (4152, 3640), (4070, 3420), (4035, 3928)], p0, n).round(2).tolist())))
print("face ar penchee, D :", dict(zip(["ch haut g", "ch bas g", "ch haut d", "ch bas d", "bague g", "bague d", "bague h", "bague b", "bouton g", "bouton d", "bouton h", "bouton b"], sur_plan("D", [(2283, 2850), (2272, 3200), (2722, 2850), (2725, 3200), (2355, 3112), (2642, 3112), (2500, 2963), (2500, 3250), (2392, 3105), (2605, 3105), (2500, 2997), (2500, 3210)], p0, n).round(2).tolist())))
# profil lateral du flanc : bord bas dans E pour x = 4.05
print("bord bas E x=4.05", sur_plan("E", [(2410, 3850), (2600, 3975), (2800, 4100), (3000, 4230), (3090, 4285), (3200, 4297), (3400, 4315), (3600, 4333), (3700, 4340)], [4.05, 0, 0], [1, 0, 0])[:, 1:].round(2).tolist())
