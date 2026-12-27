# -*- coding: utf-8 -*-
import sys; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/outils")
from ed import Ed
e = Ed("peindre.py")
e.r("""# filet de metal du bord d'attaque : largeur constante, mesuree d'equerre au bord sur la pale vue de profil
rr = np.linspace(C.R_DEBUT_COMPOSITE, C.R_POINTE, 4000); pres = EXT[None, :] & (SA < 3.0) & (RL > C.BOUCLIER_DEBUT - 1); D_BA = np.full((N, L), 9.0, np.float32)
D_BA[pres] = cKDTree(np.c_[C.bords(rr)[0], rr]).query(np.c_[XP[pres], np.broadcast_to(RL, (N, L))[pres]])[0]
""", """# filet de metal du bord d'attaque : largeur constante, mesuree d'equerre au bord sur la pale vue de profil ; au coin arrondi du bout, son bord file droit
rr = np.linspace(C.R_DEBUT_COMPOSITE, C.R_POINTE + 1, 4000); pres = EXT[None, :] & (SA < 3.0) & (RL > C.BOUCLIER_DEBUT - 1); D_BA = np.full((N, L), 9.0, np.float32)
xb = np.where(rr < 43.0, C.bords(rr)[0], C.bords(43.0)[0] + (rr - 43.0) * (C.bords(43.0)[0] - C.bords(40.0)[0]) / 3)
D_BA[pres] = cKDTree(np.c_[xb, rr]).query(np.c_[XP[pres], np.broadcast_to(RL, (N, L))[pres]])[0]
""")
e.r("""# degivreur en caoutchouc : collerette plate et tapis chauffant en relief, bout d'equerre
u = np.where(EXT, C._pchip(*zip(*C.DEGIVREUR))(R)[:, None], C.DEGIVREUR_DOS) - SA; v = C.DEGIVREUR_FIN - RL; cu, cv = C.DEGIVREUR_COLLERETTE
d_deg = coin(u, v, .14); deg = aa(d_deg); d_tapis = coin(u - cu, v - cv, .22)
plis = sum(np.exp(-((RL - q - .10 * (SA - 1.0)) / .035) ** 2) for q in C.DEGIVREUR_PLIS) * (~EXT) * rampe(d_tapis - .05, .25)
""", """# degivreur : film mat, caoutchouc au bout presque d'equerre, tapis chauffant plus epais et ses fines nervures en travers
av_ar = lambda q: np.where(EXT, q[0], q[1])[None, :] - SA
d_film = coin(av_ar(C.DEGIVREUR_FILM), C.DEGIVREUR_FIN_FILM - RL, .30); film = aa(d_film)
d_deg = coin(av_ar(C.DEGIVREUR), C.DEGIVREUR_FIN[0] + (C.DEGIVREUR_FIN[1] - C.DEGIVREUR_FIN[0]) * np.minimum(SA / np.where(EXT, *C.DEGIVREUR)[None, :], 1) - RL, .25); deg = aa(d_deg)
d_tapis = coin(av_ar(C.DEGIVREUR_TAPIS), C.DEGIVREUR_FIN_TAPIS - RL, .55)
rng = np.random.default_rng(23); plis = np.zeros((N, L), np.float32); q = 12.6
while q < 21.9:                                       # nervures fines, serrees et irregulieres ; les plus marquees a leur place
    fort = [z for z in C.DEGIVREUR_PLIS if q <= z < q + .36]; r_ = fort[0] if fort else q + .08 * rng.random()
    a_, e_, i_, d0 = (1.0, .034, .06, .10) if fort else (.28 + .40 * rng.random(), .024 + .012 * rng.random(), .10 * rng.standard_normal(), .15 + .75 * rng.random())
    plis = np.maximum(plis, a_ * np.exp(-((RL - r_ - i_ * (SA - .8) - .012 * np.sin(5 * SA + 9 * r_)) / e_) ** 2) * rampe(SA - d0, .30)); q = r_ + (.22 if fort else .20 + .16 * rng.random())
plis = plis * rampe(d_tapis - .04, .16) * np.where(EXT, .55, 1.0)[None, :]
""")
e.r("""# usure tres legere derriere le filet de metal
ero = np.exp(-np.maximum(D_BA - C.BOUCLIER_LARGE, 0) / .7) * (RL > C.BOUCLIER_DEBUT) * EXT * np.clip(.35 + .5 * n_corde, 0, 1.4)
c += (ero * .0022)[..., None]; rug += .025 * ero

# bandes de bout : blanc uni, trois petits eclats contre le filet de metal
""", """
# bandes de bout : blanc uni, deux petits eclats contre le filet de metal
""")
e.r("in ((44.05, .60, .075, .034), (42.55, .57, .050, .026), (40.62, .59, .062, .024)):", "in ((44.05, .62, .070, .030), (40.62, .61, .055, .022)):")
e.r("bla = np.array([.700, .692, .660], np.float32)", "bla = np.array([.600, .600, .575], np.float32)")
e.r("""# degivreur : bord plat, tapis en relief, plis du tapis sur la face arriere
cd = np.array([.0130, .0131, .0135], np.float32) * (1 + .07 * n_gr + .05 * n_mo)[..., None]
c = c * (1 - deg[..., None]) + cd * deg[..., None]; rug = rug * (1 - deg) + (.47 + .012 * n_gr + .012 * n_mo) * deg
h += .020 * rampe(d_deg, .05) + .034 * rampe(d_tapis, .30) + (.0004 * n_mo) * deg + .0045 * plis
""", """# degivreur : film mat a peine plus terne que la peinture, caoutchouc, tapis chauffant et nervures (epaisseurs estimees)
c *= (1 - .06 * film)[..., None]; rug = rug * (1 - film) + (.47 + .010 * n_mo) * film; h += .0018 * rampe(d_film, .02)
cd = np.array([.0145, .0148, .0155], np.float32) * (1 + .06 * n_gr + .04 * n_mo)[..., None]
c = c * (1 - deg[..., None]) + cd * deg[..., None]; rug = rug * (1 - deg) + (.52 + .012 * n_gr + .012 * n_mo + .03 * rampe(d_tapis, .1)) * deg
h += .020 * rampe(d_deg, .05) + .030 * rampe(d_tapis, .16) + (.0004 * n_mo) * deg + .0075 * plis
""")
e.r("""# filet de metal gris mat du bord d'attaque
imp = np.clip(grain * .8 + n_fin * .5 - 2.6, 0, 1)
cb = np.array([.405, .402, .394], np.float32) * (1 + .030 * n_mo + .030 * n_corde + .02 * n_gr)[..., None] * (1 - .30 * imp)[..., None]
c = c * (1 - bouc[..., None]) + cb * bouc[..., None]; rug = rug * (1 - bouc) + (.44 + .015 * n_mo + .02 * n_corde + .08 * imp) * bouc
""", """# filet de metal du bord d'attaque : gris satine uni
imp = np.clip(grain * .8 + n_fin * .5 - 2.6, 0, 1)
cb = np.array([.300, .299, .294], np.float32) * (1 + .025 * n_mo + .02 * n_gr)[..., None] * (1 - .25 * imp)[..., None]
c = c * (1 - bouc[..., None]) + cb * bouc[..., None]; rug = rug * (1 - bouc) + (.42 + .015 * n_mo + .06 * imp) * bouc
""")
e.r("""trait = np.exp(-(d_deg / .018) ** 2); c *= (1 - .45 * trait)[..., None]
""", """trait = np.exp(-(d_deg / .018) ** 2) + .35 * np.exp(-(d_film / .012) ** 2); c *= (1 - .45 * trait)[..., None]
""")
e.r("np.array([.775, .392, .019], np.float32)", "np.array([.831, .515, .021], np.float32)")
e.r("dehors, dedans = ell(a, b), ell(a - .17, b - .17)", "dehors, dedans = ell(a, b), ell(a - .18, b - .18)")
e.r("n_corde = bruit(N, L, 5, 160, 3, 4)                                            # trainees dans le sens de l'ecoulement\n", "")
e.fin()
