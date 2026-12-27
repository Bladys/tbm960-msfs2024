# -*- coding: utf-8 -*-
"""Reprises de teinte propres a la livree Raystudio (25/12/2026) : bords de porte, carenage de la porte cabine, levres, fentes de volets, bielles, anneau du radar, socles de meches, pieds d'antennes, rugosite de la SOUTE.
Chaque reprise est definie par sa PLACE sur l'avion (noeud, planche, boites en pouces H : x gauche, y haut, a vers le nez), jamais par des texels : elle survit a une nouvelle disposition des planches.
Un texel n'est repris que si : il est dans un triangle choisi et dans aucun triangle non choisi ; il est clair dans Noir integral ; la livree n'y a encore rien peint (les bandes et les lettres restent) ; ce n'est ni une vis ni un rivet (metal).
Une piece deja sombre a la source ne donne rien a faire : c'est le cas attendu quand les zones de la refonte auront noirci leurs pieces elles-memes.
noirs.py            controle seulement : ce que chaque reprise trouverait
noirs.py releve [livree ...]   couleur, rugosite et metal medians de chaque reprise dans chaque livree
livree.py noirs     pose les reprises dans sortie/"""
import os, sys, time
import numpy as np
from PIL import Image
import avion as A, rendu as R, uvmap as U, noircir as Z

Image.MAX_IMAGE_PIXELS = None
F = A.FUS; AILE = ("TBM960_AILE_GAUCHE",); TOUT = (-400., 400.)
E, V, O_, M, S = ("TBM960_%s" % k for k in ("EMPENNAGE", "VOILURE", "OUVRANTS", "MECANISME_AILE", "SOUTE")); FAR = "TBM960_FUSELAGE_AR"
BAS_PORTE = ((13., 31.5), (-27., -11.), (-222., -188.))                                      # bas de la porte cabine et son carenage fixe
# nom, modules, planche, noeuds (None : tous), boites, clair (mini de la plus forte composante), metal maxi, ecart de teinte maxi, valeur visee, rugosite visee (None : gardee), garde les ombres
# valeur visee 30 : noir de la livree. 110 : gris moyen des levres (CONTRAT ch. 9 : 105 a 116), pose seulement si la levre est encore claire (mediane > 135)
# Une vis ou un rivet garde sa teinte : metal maxi 60 (170 pour le bord bas de la porte). L'anneau du radar est a 256 : sa tranche est moitie peinte, moitie metal nu, et aucune vis n'est sur la planche VOILURE a cet endroit.
REPRISES = [
    ("bord bas et nervure de la porte cabine", F, FAR, ("PORTE_CABINE_MESH",), (BAS_PORTE,), 55, 170, 26, 30, None, False),      # bande sous le bord (0,584 ; -0,489 ; -5,348) m, retour avant, nervure avant
    ("interieur du carenage fixe de la porte", F, FAR, A.FIXES, (BAS_PORTE,), 55, 170, 40, 30, None, False),                    # (0,603 ; -0,572 ; -5,105) et appret (0,499 ; -0,552 ; -5,097)
    ("levre des portes", F, O_, ("PORTE_CABINE_MESH", "PORTE_PILOTE_MESH"), ((TOUT,) * 3,), 135, 40, 12, 110, None, False),
    ("fentes de volets, d'ailerons et d'aerofreins", AILE, M, ("AILES_G_MESH",), ((TOUT, TOUT, (-200., -157.)),), 55, 60, 40, 30, None, True),
    ("bielles de volet", AILE, M, ("BIELLE_2_G_MESH", "BIELLE_3_G_MESH", "BIELLE_4_G_MESH"), ((TOUT,) * 3,), 55, 256, 40, 30, None, True),
    ("anneau de la nacelle radar", AILE, V, ("AILES_G_MESH",), (((165., 191.), (-14., 6.), (-131.6, -129.2)),), 55, 256, 40, 30, 79, False),
    ("joint de la nacelle radar", AILE, M, ("AILES_G_MESH",), (((165., 191.), (-14., 6.), (-144.4, -129.)),), 55, 60, 40, 30, None, False),
    ("socles de meches", AILE, M, ("AILES_G_MESH", "AILERON_G_MESH"), (((200., 260.), TOUT, (-200., -157.)),), 55, 60, 40, 30, None, True),
    ("pieds d'antennes", F, E, A.FIXES, ((TOUT, (24., 60.), (-330., -60.)), ((-26., 26.), (-60., -17.), (-330., -60.))), 55, 60, 40, 30, None, False),
]
CLAIR_MAX = {"levre des portes": 190}                                                         # la levre vaut 140 a 178 ; les anneaux de haut-parleur du bas (206) restent gris clair : ils le sont sur le vrai (portes/CAHIER.md, P10 et tableau des teintes ; contre_examen_1/CAHIER.md, ligne 10 des portes)
SAUF = {"levre des portes": ((TOUT, (11., 27.), (-222.5, -207.)),)}                           # la marche du hublot de la porte cabine (y 13 a 25,3, a -220,2 a -209,3) garde son gris clair, comme les autres hublots
SOUTE_G = 79                                                                                 # .31 : meme satine que la peau du fuselage


def planche(modules, nom):
    A.attends(1.5, nom); return A.complet(modules=modules, garde=lambda a, b, c, d: d == nom + "_ALBD.png")


def zone(L, r, n):
    """texels (n, n) des triangles choisis par la reprise, hors ceux que partage un triangle non choisi, et leurs nombres"""
    nn = np.array([g["noeud"] for g in L.groupes]); c = L.P.mean(1); z = np.zeros(len(c), bool)
    for B in r[4]: z |= np.all([(c[:, k] > B[k][0]) & (c[:, k] < B[k][1]) for k in range(3)], 0)
    for B in SAUF.get(r[0], ()): z &= ~np.all([(c[:, k] > B[k][0]) & (c[:, k] < B[k][1]) for k in range(3)], 0)
    if r[3] is not None: z &= np.isin(nn[L.g], r[3])
    if not z.any(): return None, 0, 0
    m = U.remplit(L.UV[z], n) >= 0; t = m.sum(); m &= ~(U.remplit(L.UV[~z], n) >= 0) if (~z).any() else m; return m, int(z.sum()), int(t - m.sum())


def cherche(r, L, a, c):
    n, k = a.shape[0], c.shape[0]; f = n // k; m, nt, part = zone(L, r, n)
    if m is None: return None, 0, 0
    C2 = c if f == 1 else np.repeat(np.repeat(c, f, 0), f, 1); h = a.max(2).astype(np.int16); return m & (h > r[5]) & (h < CLAIR_MAX.get(r[0], 256)) & (C2[..., 2] < r[6]) & (h - a.min(2) < r[7]), nt, part


def pose():
    T = R.SORTIE; par = {}
    for r in REPRISES: par.setdefault((r[1], r[2]), []).append(r)
    for (mod, nom), l in par.items():
        fa, fc = nom + "_ALBD.png", nom + "_COMP.png"
        if not os.path.exists(R.NOIR + "/" + fa): A.alerte("reprises : planche %s absente" % nom); continue
        L = planche(mod, nom); t0 = time.time(); a0, c0 = (np.array(Image.open(R.NOIR + "/" + x)) for x in (fa, fc)); a, c = (np.array(Image.open(T + "/" + x)) for x in (fa, fc)); f = a.shape[0] // c.shape[0]; change = False
        for r in l:
            q = sorted(set(r[3] or ()) - {g["noeud"] for g in L.groupes}) if r[3] is not A.FIXES else []
            if q: A.alerte("reprise « %s » : noeuds absents de la planche %s : %s" % (r[0], nom, ", ".join(q)))
            w, nt, part = cherche(r, L, a0, c0)
            if w is None: A.alerte("reprise « %s » : AUCUN TRIANGLE a cet endroit, a verifier" % r[0]); continue
            w &= (a == a0).all(2); k = int(w.sum())
            if r[8] > 60 and k and np.median(a0[w].max(1)) <= 135: k = 0
            if not k: print("reprise « %s » : %d triangles, deja a la bonne teinte" % (r[0], nt), flush=True); continue
            v = a0[w].astype(float); h = v.max(1); q = np.clip(h / np.median(h), .55, 1.08) if r[10] else np.clip(1 + (h / np.median(h) - 1) * .35, .8, 1.1); a[w] = np.clip(np.round(r[8] * q), 0, 255).astype(np.uint8)[:, None]
            b = w if f == 1 else w.reshape(c.shape[0], f, c.shape[0], f).mean((1, 3)) >= .5; met = int(np.median(c0[..., 2][b])) if b.any() else 0; c[..., 2][b] = 0
            if r[9] is not None: c[..., 1][b] = r[9]
            elif r[8] < 60: c[..., 1][b] = np.maximum(c[..., 1][b], 100)                      # une ombre ne brille pas : rugosite d'au moins .39
            change = True; print("reprise « %s » : %d triangles, %d texels %s -> %s, metal %d -> 0, %d texels partages laisses" % (r[0], nt, k, np.median(v, 0).astype(int), np.median(a[w], 0).astype(int), met, part), flush=True)
        if change:
            for x, y in ((fa, a), (fc, c)): Image.fromarray(y).save(T + "/" + x, optimize=False, compress_level=9)
        print("   %s : %.0f s" % (nom, time.time() - t0), flush=True); del a0, c0, a, c, L
    soute()


def soute():
    """portes de la roue avant et bord de peau de la planche SOUTE : la peinture noire y brillait plus (.14 a .19) que le reste de la peau ; elle passe a .31. Pas de vernis."""
    fa, fc = S + "_ALBD.png", S + "_COMP.png"
    if not os.path.exists(R.NOIR + "/" + fc): A.alerte("rugosite de la SOUTE : planche absente"); return
    c = np.array(Image.open(R.SORTIE + "/" + fc)); a = np.array(Image.open(R.SORTIE + "/" + fa)); n, k = a.shape[0], c.shape[0]; f = n // k; L = planche(A.MODULES, S); C = U.remplit(L.UV, k) >= 0; h = a.max(2) if f == 1 else a.reshape(k, f, k, f, 3).max((1, 3, 4)); w = C & (h < 45) & (c[..., 2] < 32) & (c[..., 1] < 76); v = c[..., 1][w].astype(float)
    if not len(v): print("reprise « SOUTE, rugosite » : aucune peinture noire plus lisse que .30, deja faite", flush=True); return
    c[..., 1][w] = np.round(SOUTE_G + np.clip((v - np.median(v)) * .4, -3, 3)).astype(np.uint8); Image.fromarray(c).save(R.SORTIE + "/" + fc, optimize=False, compress_level=9); print("reprise « SOUTE, rugosite » : %d texels, %.2f -> %.2f" % (len(v), np.median(v) / 255, np.median(c[..., 1][w]) / 255), flush=True)


def releve(livrees):
    cle, L = None, None
    for r in sorted(REPRISES, key=lambda r: (r[1], r[2])):
        if (r[1], r[2]) != cle: L = planche(r[1], r[2]); cle = (r[1], r[2])
        print("« %s » (%s)" % (r[0], r[2][7:])); g = {}
        for liv in livrees:
            d = A.TEXTURES + ("." + liv if liv != "base" else "") if liv != "sortie" else R.SORTIE; p = [q for q in (d, A.TEXTURES) if os.path.exists(q + "/" + r[2] + "_ALBD.png")]
            if not p: print("   %-20s planche absente" % liv); continue
            a, c = (np.asarray(Image.open(p[0] + "/" + r[2] + s)) for s in ("_ALBD.png", "_COMP.png")); n = c.shape[0]
            if n not in g: g[n] = zone(L, r, n)
            m, nt, part = g[n]
            if m is None: print("   aucun triangle"); break
            f = a.shape[0] // n; x, y = a[::f, ::f][m], c[m]; h = x.max(1); print("   %-20s %5d triangles, couleur mediane %s, clairs (> 135) %4.1f %%, rugosite %d, metal %d%s" % (liv, nt, np.median(x, 0).astype(int), 100 * (h > 135).mean(), np.median(y[:, 1]), np.median(y[:, 2]), "" if p[0] == d else "   (planche de la base)"), flush=True)


if __name__ == "__main__":
    q = sys.argv[1:]
    if q[:1] == ["releve"]: releve(q[1:] or ["base", "BLANC_NEUTRE", "NOIR_INTEGRAL", "RAYSTUDIO_N530VX", "sortie"])
    else:
        cle = None
        for r in REPRISES:
            if (r[1], r[2]) != cle: L = planche(r[1], r[2]); cle = (r[1], r[2]); a, c = (np.asarray(Image.open(R.NOIR + "/" + r[2] + s)) for s in ("_ALBD.png", "_COMP.png"))
            w, nt, part = cherche(r, L, a, c); print("%-46s %6d triangles, %7s texels clairs, %d partages" % (r[0], nt, w.sum() if w is not None else "-", part), flush=True)
