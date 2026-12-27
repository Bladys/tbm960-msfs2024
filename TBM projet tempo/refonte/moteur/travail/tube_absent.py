# -*- coding: utf-8 -*-
"""Le gros tube inox en venturi : fabrique dans le code, efface par l'export. Nous / nous avec la piece remise (rose) / vrai 960 a 854 s, meme camera."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from pbr import *
import base, pickle
S = etire(charge_pbr(["CAPOT", "MOTEUR", "FUSELAGE"], pose_porte(3.33, 0))); base.ZZ["854"] = (0, 0, 1); G = pickle.load(open(TR + "sources.pkl", "rb")); A = pickle.load(open(TR + "absents.pkl", "rb"))["absent"]
n = "TUBES_PRELEVEMENT"; t = G[n]["tri"][A[n]] * IN; print("triangles effaces de", n, ":", len(t)); c = t.mean(1) / IN; print("etendue x %.1f %.1f y %.1f %.1f s %.1f %.1f" % (c[:, 0].min(), c[:, 0].max(), c[:, 1].min(), c[:, 1].max(), (-3.85 - c[:, 2]).min(), (-3.85 - c[:, 2]).max()))
aj = [dict(module="ABSENT", noeud=n, mat="", V=t, N=None, UV=np.zeros((len(t), 3, 2)), alb=None, orm=None, nor=None, fac=np.array([.85, .03, .55]), mf=0., rf=.6)]; aj = etire(aj)
b = (190, 330, 760, 790); k = 640 / (b[2] - b[0]); o = vue_video_pbr(S, "854", b, k); o2 = vue_video_pbr(S + aj, "854", b, k); p = Image.open(T + "compartiment/v854.jpg").convert("RGB").crop(tuple(int(2 * v) for v in b)).resize(o.size, Image.LANCZOS); cote_a_cote([o, o2, p], o.height, "tube_absent_854.png", ["nous, dans le jeu", "nous + le tube efface (rose)", "vrai 960 (video, 854 s)"]); print(o.size)
