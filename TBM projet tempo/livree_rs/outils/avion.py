# -*- coding: utf-8 -*-
"""Avion complet (LOD choisi) dans le repere H en pouces (x gauche, y haut, a nez), pieces mobiles a leur position de repos (portes et trappes fermees).
Sert a la livree Raystudio N530VX : tous les triangles, avec texture, UV, normales, module et noeud. Priorite basse et peu de memoire : le simulateur peut tourner en meme temps."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2"); os.environ.setdefault("OMP_NUM_THREADS", "2")
import ctypes, sys
import numpy as np
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x40)                       # priorite inactive
except Exception: pass
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gltf_np import Modele, trs

ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.dirname(ICI); TRAVAIL = os.path.join(RAC, "travail")
T = os.path.dirname(RAC); MODELES = os.path.join(TRAVAIL, "modeles") if os.path.isdir(os.path.join(TRAVAIL, "modeles")) else os.path.join(T, "avion", "projet", "model"); IN = .0254
AXE = trs((-.0057153, -.0019062, -.0001663), (.00872355, -.02617595, .00022843, .99961926))      # noeud TBM960_AXE_HELICE (repris de allege/scene.py)
MODULES = ("TBM960_CAPOT", "TBM960_FUSELAGE", "TBM960_HELICE", "TBM960_MOTEUR", "TBM960_TRAIN", "TBM960_AILE_GAUCHE", "TBM960_AILE_DROITE", "TBM960_TRAIN_GAUCHE", "TBM960_TRAIN_DROIT")


def tour(deg):
    a = np.radians(deg) / 2; return trs(r=(0, 0, np.sin(a), np.cos(a)))


TEXTURES = os.path.join(T, "avion", "projet", "texture"); PARTAGEES = ("TBM960_AILE", "TBM960_VOILURE", "TBM960_MECANISME_AILE", "TBM960_TRAIN_PRINCIPAL", "TBM960_AILE_ETIQUETTES")


def image(m, t, mat=None, sorte=None):
    if t is None:                                                                            # aile droite et trains : memes textures que l'aile gauche, meme quand le glTF n'en nomme aucune
        n = "%s_%s.png" % (mat, sorte); return n if mat in PARTAGEES and os.path.exists(os.path.join(TEXTURES, n)) else None
    tx = m.j["textures"][t["index"]]; s = tx.get("source")
    if s is None: s = next(iter(tx["extensions"].values()))["source"]
    return os.path.basename(m.j["images"][s]["uri"].replace("\\", "/"))


class Lot:
    """triangles : P (n,3,3) en pouces H, N (n,3,3), UV (n,3,2), g (n,) numero du groupe ; groupes : liste de dict(module, noeud, mat, alb, comp, norm, facteur, alpha, invisible, deux)"""

    def __init__(self): self.P, self.N, self.UV, self.g, self.groupes = [], [], [], [], []

    def ajoute(self, module, niv=0, temps=None, base=None, sans=(), dossier=MODELES, garde=None):
        m = Modele(os.path.join(dossier, "%s_LOD%d.gltf" % (module, niv))); W = m.mondes(temps); B = np.eye(4) if base is None else base
        if module == "TBM960_HELICE": B = AXE @ B
        for nom, (i, k), mat, X, I in m.morceaux(temps, B):
            nu = lambda s: s[:-3] if len(s) > 3 and s[-3:-1] == "_L" else s; anc = [nu(a) for a in m.ancetres(i)]
            if set(anc) & set(sans): continue
            q = mat.get("pbrMetallicRoughness", {}); nm = mat.get("name", ""); alb = image(m, q.get("baseColorTexture"), nm, "ALBD")
            if garde is not None and not garde(module, nu(nom), mat.get("name", ""), alb): continue
            p = m.j["meshes"][m.N[i]["mesh"]]["primitives"][k]; a = p["attributes"]; Nn = m.lit(a["NORMAL"]).astype(np.float32)
            if "skin" in m.N[i]:
                s = m.j["skins"][m.N[i]["skin"]]; BI = m.lit(s["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); J = np.stack([W[q_] @ b for q_, b in zip(s["joints"], BI)])[:, :3, :3]; Nn = np.einsum("vj,vjab,vb->va", m.lit(a["WEIGHTS_0"]).astype(np.float32), J.astype(np.float32)[m.lit(a["JOINTS_0"])], Nn)
            else: Nn = Nn @ W[i][:3, :3].T
            Nn = Nn @ B[:3, :3].T; UV = m.lit(a["TEXCOORD_0"]) if "TEXCOORD_0" in a else np.zeros((len(X), 2)); e = mat.get("extensions", {})
            self.P.append((X[I] / IN).astype(np.float32)); self.N.append(Nn[I].astype(np.float32)); self.UV.append(np.asarray(UV)[I].astype(np.float32)); self.g.append(np.full(len(I), len(self.groupes), np.int32))
            self.groupes.append(dict(module=module, noeud=nu(nom), anc=anc, mat=mat.get("name", ""), alb=alb, comp=image(m, q.get("metallicRoughnessTexture"), nm, "COMP"), norm=image(m, mat.get("normalTexture"), nm, "NORM"), facteur=q.get("baseColorFactor", [1, 1, 1, 1]), rug=q.get("roughnessFactor", 1.), metal=q.get("metallicFactor", 1.), alpha=mat.get("alphaMode", "OPAQUE"), deux=bool(mat.get("doubleSided")), invisible="ASOBO_material_invisible" in e or mat.get("name", "").startswith(("TBM960_COLLISION", "TBM960_CLIC")), n=len(I)))
        return m

    def ferme(self):
        for k in ("P", "N", "UV", "g"): v = getattr(self, k); setattr(self, k, None); setattr(self, k, np.concatenate(v)); del v
        return self


def dehors(module, noeud, mat, alb):
    """garde seulement ce qui se voit de l'exterieur, portes fermees : ni moteur, ni cabine, ni mecanisme interne du capot"""
    return not mat.startswith(("TBM960_CABINE", "TBM960_CAPOT_INT", "TBM960_LAMPE")) and not noeud.startswith(("GPU_CABLE", "ESC_", "ESCALIER", "ROUE_FLOUE", "ROUE_COLLISION"))


def complet(niv=0, temps=None, tour_helice=18.0, pas=None, modules=MODULES, sans=("PROP_ROTATION",), niveaux=None, garde=None):
    """temps : {module: {animation: seconde}}"""
    L = Lot(); temps = temps or {}
    for m in modules:
        q = (niveaux or {}).get(m, niv); t = dict(temps.get(m, {}))
        if m == "TBM960_HELICE" and pas is not None: t["PROPELLER_PITCH"] = (90 - pas) / 30
        L.ajoute(m, q, t, base=tour(tour_helice) if m == "TBM960_HELICE" else None, sans=sans, garde=garde)
    return L.ferme()


if __name__ == "__main__":
    L = complet(garde=dehors); print(len(L.P), "triangles"); c = {}
    for g in L.groupes: k = (g["module"], g["mat"]); c[k] = c.get(k, 0) + g["n"]
    for k, v in c.items(): print("%-22s %-34s %8d" % (*k, v))
