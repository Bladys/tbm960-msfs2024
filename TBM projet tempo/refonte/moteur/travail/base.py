# -*- coding: utf-8 -*-
"""Outils communs de l'examen du moteur : scene du jeu, cameras de la video du vrai 960, comparaisons cote a cote.
Rien n'est ecrit hors de refonte/moteur (les fichiers temporaires du lanceur de rayons y sont rediriges)."""
import sys, os, json, math
sys.dont_write_bytecode = True
T = "H:/TBM 980/TBM 960/TBM projet tempo/"
sys.path.insert(0, T + "pause_2412/retour_2512")
import numpy as np
import scene
from scene import *
from PIL import Image, ImageDraw, ImageFont
MOI = T + "refonte/moteur/"; TR = MOI + "travail/"
scene.ICI = TR
IN = .0254


def pose_porte(g=3.33, d=0.0):
    a = {}
    if g: a["CAPOT_PORTE_G"] = g
    if d: a["CAPOT_PORTE_D"] = d
    return dict(CAPOT=a)


def ensemble(g=3.33, d=0.0, modules=("CAPOT", "MOTEUR", "FUSELAGE"), niveau=0, puits=False):
    """Ce que le jeu affiche capot ouvert : COMPARTIMENT_MOTEUR + MOTEUR_OUVERTURES ; MOTEUR_PUITS est cache par le jeu quand une porte est ouverte."""
    S = charge(list(modules), pose_porte(g, d), niveau=niveau)
    S = [s for s in S if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]
    if not puits: S = [s for s in S if not s["noeud"].startswith("MOTEUR_PUITS")]
    return S


def V(x, y, s):
    """pouces, station -> metres du modele"""
    return np.array([x, y, -3.85 - s]) * IN


C9 = json.load(open(T + "compartiment/cams9.json"))


def cam_video(im):
    return C9[im]


def projette(im, P):
    """Points (metres, repere du modele) -> pixels de l'image de la video (taille C9[im]['taille'])."""
    c = C9[im]; P = np.atleast_2d(np.asarray(P, float)) / IN; R = np.array(c["R"]); X = (P - np.array(c["C"])) @ R.T
    x, y = X[:, 0] / X[:, 2], X[:, 1] / X[:, 2]; k = c.get("k1", 0.0); r = x * x + y * y; f = 1 + k * r
    return np.c_[c["f"] * x * f + c["cx"], c["f"] * y * f + c["cy"]], X[:, 2]


def legende(im, texte, haut=26):
    q = Image.new("RGB", (im.width, im.height + haut), (20, 20, 20)); q.paste(im, (0, haut)); d = ImageDraw.Draw(q)
    try: f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 17)
    except Exception: f = ImageFont.load_default()
    d.text((8, 1), texte, fill=(255, 255, 255), font=f); return q


def cote_a_cote(L, h, nom, textes=None):
    """Images mises a la meme hauteur h, cote a cote, avec leur legende."""
    R = []
    for i, q in enumerate(L):
        q = q if isinstance(q, Image.Image) else Image.open(q).convert("RGB"); q = q.convert("RGB").resize((int(q.width * h / q.height), h), Image.LANCZOS)
        R.append(legende(q, textes[i]) if textes else q)
    W = sum(q.width for q in R) + 6 * (len(R) - 1); o = Image.new("RGB", (W, R[0].height), (255, 255, 255)); x = 0
    for q in R: o.paste(q, (x, 0)); x += q.width + 6
    nom = nom if os.path.isabs(nom) else TR + nom; o.save(nom); return o


# ---------------------------------------------------------------- vue de notre modele depuis la camera de la video
R5 = 1200 * 1152 / 2640
ZZ = {"874": (310, 330, 2.249), "876": (310, 230, 2.249), "877": (0, 0, 1.645), "873": (0, 380, 1.649), "865g": (0, 250, 1.649), "865d": (R5, 250, 1.649), "906": (450, 370, 2.707)}


def etire(S):
    """Les cameras ont ete calees avec une station de la video un peu differente de la notre (mesure.py : SM) : on etire notre modele d'autant avant de le regarder."""
    R = []
    for s in S:
        q = dict(s); W = s["V"].copy(); st = -W[..., 2] / IN - 3.85; W[..., 2] = -(3.85 + (st - 31.6) / .967 + 31.53) * IN; q["V"] = W; R.append(q)
    return R


def vue_video(S, im, boite, k=2.0, nom=None, deja=False, **kw):
    """boite : cadre en pixels de l'agrandissement zz<im> ; k : grandissement. Rend l'image de notre modele, meme place, meme objectif, meme cadre."""
    n = im[:3]; c = C9[n]; x0, y0, kz = ZZ[im] if im in ZZ else (0, 0, 1); R = np.array(c["R"]); C_ = np.array(c["C"]); f = c["f"]; k1 = c["k1"]
    W, H = int((boite[2] - boite[0]) * k), int((boite[3] - boite[1]) * k)
    X, Y = np.meshgrid((np.arange(W) + .5) / k + boite[0], (np.arange(H) + .5) / k + boite[1]); u = (x0 + X / kz - c["cx"]) / f; v = (y0 + Y / kz - c["cy"]) / f
    r = u * u + v * v; q = 1 - k1 * r; D = np.stack([u * q, v * q, np.ones_like(u)], -1)                              # rayon dans le repere de la camera
    m = D[H // 2, W // 2]; a = m @ R; a /= np.linalg.norm(a); rr = np.cross(a, (0, 1., 0)); rr /= np.linalg.norm(rr); up = np.cross(rr, a); G = D @ R; p = G @ a; px, py = (G @ rr) / p, (G @ up) / p; g = max(abs(py).max(), abs(px).max() * H / W) * 1.02
    HR = int(H * 1.25); WR = int(W * 1.25); I, Q, Xr = rend(S if deja else etire(S), camera(C_ * IN, a, rr, g), WR, HR, None, **kw)
    A = np.asarray(I); i = np.clip(((1 - py / g) * HR / 2).astype(int), 0, HR - 1); j = np.clip(((px / g * HR + WR) / 2).astype(int), 0, WR - 1); o = Image.fromarray(A[i, j])
    if nom: o.save(nom)
    return o, Q[i, j]


def photo(im, boite, k=2.0):
    return Image.open(T + "compartiment/zz%s.png" % im).convert("RGB").crop(boite).resize((int((boite[2] - boite[0]) * k), int((boite[3] - boite[1]) * k)), Image.LANCZOS)
