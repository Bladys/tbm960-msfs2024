# -*- coding: utf-8 -*-
"""Assemble les modules de l'avion dans un etat donne, pour savoir ce qui se voit de l'exterieur."""
import os, subprocess, sys
import numpy as np
from gltf_np import Modele, trs

ICI = os.path.dirname(os.path.abspath(__file__)); TRAVAIL = os.path.join(ICI, "..", "travail"); MODELES = os.path.join(ICI, "..", "..", "avion", "projet", "model")
AXE = trs((-.0057153, -.0019062, -.0001663), (.00872355, -.02617595, .00022843, .99961926))      # noeud TBM960_AXE_HELICE, decalage de 1,10 m retire comme pour les autres modules


def tour(deg):
    a = np.radians(deg) / 2; return trs(r=(0, 0, np.sin(a), np.cos(a)))


def matiere(m):
    """1 : deux faces ; 2 : n'arrete pas la vue (glace, etiquette, zone de clic, tamis) ; 16 : jamais dessinee."""
    e = m.get("extensions", {}); f = 0
    if m.get("doubleSided"): f |= 1
    if m.get("alphaMode", "OPAQUE") != "OPAQUE": f |= 2
    if "ASOBO_material_invisible" in e or m.get("name", "").startswith("TBM960_COLLISION"): f |= 2 | 16
    return f


class Scene:
    def __init__(self): self.P, self.F, self.T, self.n = [], [], [], 0

    def ajoute(self, module, niv=0, temps=None, sans=(), seulement=None, base=None, dossier=MODELES, cible=None):
        """sans / seulement : noms de noeuds (eux et leurs descendants). cible : fonction (noeud, matiere) -> bool."""
        m = Modele(os.path.join(dossier, "%s_LOD%d.gltf" % (module, niv)))
        for nom, cle, mat, X, I in m.morceaux(temps, AXE @ base if base is not None else (AXE if module == "TBM960_HELICE" else None)):
            nu = lambda s: s[:-3] if len(s) > 3 and s[-3:-1] == "_L" else s; anc = {nu(a) for a in m.ancetres(cle[0])}
            if anc & set(sans) or (seulement and not anc & set(seulement)): continue
            f = matiere(mat)
            if f & 16: continue
            c = 4 if cible and cible(nu(nom), mat) else 0; k = len(I); self.P.append(X[I].reshape(-1, 9).astype(np.float32)); self.F.append(np.full(k, (f & 3) | c, np.uint8)); self.T.append((self.n, k, module, niv, cle, nu(nom), mat.get("name", ""))); self.n += k
        return m

    def ecrit(self, nom, retire=None):
        P = np.vstack(self.P); F = np.concatenate(self.F)
        if retire is not None: F = F | (retire.astype(np.uint8) * 8)
        t, d = os.path.join(TRAVAIL, nom + ".tri"), os.path.join(TRAVAIL, nom + ".drap")
        with open(t, "wb") as s: s.write(np.int32(len(P)).tobytes()); s.write(P.tobytes())
        F.tofile(d); return t, d


def fuite(nom, sc, n1=256, n2=2048, fils=4):
    t, d = sc.ecrit(nom); s = os.path.join(TRAVAIL, nom + ".fuite"); r = subprocess.run([os.path.join(ICI, "rayons.exe"), "fuite", t, d, s, str(n1), str(n2), str(fils)], capture_output=True, text=True, encoding="cp850"); print("  ", nom, ":", r.stdout.strip().replace("\n", " | "), r.stderr[-400:], flush=True); assert r.returncode == 0
    x = np.fromfile(s, np.uint16).reshape(-1, 2); os.remove(t); os.remove(d); os.remove(s); return x
