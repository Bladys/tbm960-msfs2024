# -*- coding: utf-8 -*-
"""Le niveau 1 vu de pres, a cote de l'original complet : 8, 10 et 13 m, a hauteur d'yeux, un pixel de l'image pour un pixel de l'ecran du joueur (2560 x 1440).
    python niveau1_de_pres.py <dossier de l'original : ancien modele, ou les quatre modeles eux-memes> <dossier des quatre modeles> [niveau=1] [dist=8,10,13] [nom=niveau1_de_pres]
Ecrit niveau1_de_pres_ouvert.png et niveau1_de_pres_ferme.png : une ligne par endroit (porte de cabine et escalier, porte du pilote et marches, pointe du carenage, soute avant), une paire original / niveau 1 par distance."""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); T = os.path.normpath(os.path.join(ICI, "..", "..")); sys.path.insert(0, ICI)
from rapide import SC, VU
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import decoupe as DC
from gltf_np import Modele
VIEUX, NEUF = sys.argv[1:3]; opt = dict(a.split("=", 1) for a in sys.argv[3:]); Q = int(opt.get("niveau", 1)); DIST = [float(x) for x in opt.get("dist", "8,10,13").split(",")]; F = 1834.0; L, H = 400, 470; CP = os.path.join(T, "refonte", "avion", "projet", "model"); YEUX = .35      # yeux a 1,70 m du sol
OUV = dict(PORTE_CABINE=6.67, PORTE_PILOTE=5.33, PORTE_COFFRE=5.0); LIEUX = [("porte de cabine, escalier", (.85, .05, -5.15), 70), ("porte du pilote, marches", (.85, .0, -2.85), 65), ("pointe du carenage", (.62, -.35, -5.5), 118), ("soute avant, prise de parc", (.65, -.1, -1.95), 60)]


def modules(d): return [m[7:] for m in DC.MODELES] if os.path.exists(os.path.join(d, "TBM960_PORTES_LOD0.gltf")) else ["FUSELAGE"]


def scene(d, noms, q, etat):
    S = []
    for m in noms: b = {a["name"]: max(float(M.lit(s["input"])[-1]) for s in a["samplers"]) for M in [Modele(os.path.join(d, "TBM960_%s_LOD0.gltf" % m))] for a in M.j.get("animations", [])}; S += SC.charge([m], {m: {k: min(v, b[k]) for k, v in etat.items() if k in b}}, niveau=q, dossier=d)
    return [s for s in S if not s["noeud"].startswith(("GPU_CABLE", "CABLE_PP"))]


AU = scene(CP, ["CAPOT", "AILE_GAUCHE", "TRAIN", "POSTE"], 0, {}); P = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 17)
for etat, o in (("ouvert", OUV), ("ferme", {})):
    A, B = scene(VIEUX, modules(VIEUX), 0, o) + AU, scene(NEUF, modules(NEUF), Q, o) + AU; larg = 2 * len(DIST) * (L + 6); im = Image.new("RGB", (larg, len(LIEUX) * (H + 26)), "white"); dr = ImageDraw.Draw(im)
    for i, (nom, c, az) in enumerate(LIEUX):
        for j, d in enumerate(DIST):
            c_ = np.array(c); a = np.radians(az); y = (YEUX - c_[1]) / d; o_ = c_ + d * np.array([np.sin(a) * np.sqrt(1 - y * y), y, np.cos(a) * np.sqrt(1 - y * y)]); K = VU.camera(o_[None], c_[None], H / 2 / F)[0]
            for k, (S, t) in enumerate(((A, "original"), (B, "niveau %d" % Q))): x, y_ = (2 * j + k) * (L + 6), i * (H + 26); im.paste(Image.fromarray(np.asarray(SC.rend(S, K, L, H, None, soleil=(.62, .70, .36))[0])), (x, y_ + 24)); dr.text((x + 4, y_ + 2), "%s, %g m : %s" % (nom, d, t), font=P, fill="black")
    f = os.path.join(ICI, "%s_%s.png" % (opt.get("nom", "niveau%d_de_pres" % Q), etat)); im.save(f); print(f, im.size, flush=True)
