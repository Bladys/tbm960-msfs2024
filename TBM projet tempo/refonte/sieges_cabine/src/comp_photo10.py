import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from calage import *
O = MOI + "images/"; ph = Image.open(T + "cockpit_d/cabine/images/10_daher_dossiers_ruban_rouge.jpg").convert("RGB"); k = ph.width / 2352.; q = lambda L: [(x * k, y * k) for x, y in L]
K, p = cale(ph.size, dict(VITRE_HUBLOT_R3=q([(655, 395), (700, 368), (745, 375), (768, 420), (765, 520), (740, 620), (700, 655), (640, 655), (625, 610), (628, 520), (640, 450)]), VITRE_HUBLOT_R4=q([(880, 480), (910, 458), (930, 470), (935, 500), (925, 570), (905, 640), (875, 650), (858, 630), (860, 560), (868, 510)]), VITRE_HUBLOT_F3=q([(1610, 440), (1630, 400), (1660, 393), (1700, 430), (1722, 520), (1730, 610), (1725, 655), (1690, 655), (1650, 600), (1620, 510)])),
            [((-.24, .54, -6.10), q([(1065, 520)])[0]), ((.25, .54, -6.10), q([(1350, 520)])[0])], [(0, .35, -4.3), (0, .4, -4.2), (0, .3, -4.5)], (0, .1, -5.9), 1000, sp=60, sc=20)
S = charge(["FUSELAGE"], scene.FERME, lambda n, m: not n.startswith(("IMMAT", "GPU_CABLE", "CABLE_PP")))
a, Q, X = rend(S, K, 1200, 800, O + "cabine_photo10.png", x2=2, cle=(0, 1, .1), force=.15, expo=2.0, fond=(.85, .92, 1.0))
cote([("NOUS, cabine 0.7.0, vue du poste vers l'arriere", a), ("VRAI TBM 960 (photo Daher, 2022)", ph)], O + "comp_cabine_allee_vrai960.png", 620)
