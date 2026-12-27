# -*- coding: utf-8 -*-
"""Teinte de nos faces sous la photo du vrai 960 (F-HAHF) : levre, bande a rivets, noir, joues du renfoncement."""
from pointe import *
K = np.load(ICI + "cam_hahf_portes.npy").astype(np.float32); W, h = round(1540 * 2.2), round(1056 * 2.2); S = charge(["FUSELAGE"])
def px(xz, yz): return (round(880 * 2.2 + xz / 2), round(55 * 2.2 + 180 - 26 + yz / 2))
P = {"levre avant": (72, 640), "levre bord bas": (800, 105), "bande a rivets": (140, 640), "noir du chant": (112, 640), "jonc de la tablette": (560, 566), "joue avant du renfoncement": (500, 330), "retour du carenage": (800, 40), "habillage clair": (350, 900), "encadrement du hublot": (700, 720), "bague": (447, 262), "goujon": (322, 372)}
pointe(S, K, W, h, [px(*v) for v in P.values()], " / ".join(P))
