# -*- coding: utf-8 -*-
"""Textures finales MSFS 2024 du train avant, a partir des cartes cuites par cuire_train.py.
python peindre_train.py <dossier de travail> <dossier texture> [lettres TSR]      (numpy, pillow, scipy)

Jeux : TBM960_TRAIN (jambe et mecanisme), TBM960_SOUTE (puits, trappes, attaches), TBM960_ROUE.
La patine (patine.py) pose l'usure et les salissures d'un avion en service ; NEUF=1 dans l'environnement la supprime.
La peau du ventre et des trappes est noir brillant dans la livree du demonstrateur ; la variante texture.BLANC_NEUTRE la rend blanche, comme le capot, et texture.NOIR_INTEGRAL noir satine.
La bande du haut de TBM960_ROUE est reservee a la roue floue : exporter_train.py y ecrit la moyenne des couleurs sur un tour.
Tailles : couleur a la taille cuite (4096) ; COMP a la moitie, et le relief des logements et trappes aussi. La COMP de la roue reste entiere ici : exporter_train.py la reduit apres y avoir ecrit la roue floue."""
import sys, os, json, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import peindre_moteur as PM
from peindre_moteur import srgb, lineaire, bruit, lis, comble, ecris, normale, comp, PEINTURE
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import patine as PA
import pieces_train_lettres as PL

# patine.py lit seulement les cotes du train ; cotes_train n'a pas besoin de Blender tant qu'on n'appelle pas la peau du capot
for _m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"):
    if _m not in sys.modules:
        from unittest.mock import MagicMock
        sys.modules[_m] = MagicMock()
import cotes_train as K

T, SORTIE = sys.argv[1], sys.argv[2]; LETTRES = sys.argv[3] if len(sys.argv) > 3 else "TSR"; PM.T, PM.SORTIE = T, SORTIE
BLANC = os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE)) + ".BLANC_NEUTRE"); NOIR = BLANC.replace(".BLANC_NEUTRE", ".NOIR_INTEGRAL")
JEUX = dict(T=("train", "TBM960_TRAIN"), S=("soute", "TBM960_SOUTE"), R=("roue", "TBM960_ROUE"))
ORDRE = open(os.path.join(T, "finitions_ordre.txt"), encoding="utf-8").read().split("\n")


def demi(sortie, sorte, dossier):
    """Ramene une carte deja ecrite a la moitie de sa taille : moyenne de quatre pixels ; les vecteurs du relief retrouvent la norme 1."""
    f = os.path.join(dossier, "%s_%s.png" % (sortie, sorte)); a = np.asarray(Image.open(f).convert("RGB"), np.float32) / 255; h, l = a.shape[:2]; a = a.reshape(h // 2, 2, l // 2, 2, 3).mean((1, 3))
    if sorte == "NORM": v = a * 2 - 1; a = v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6) * .5 + .5
    Image.fromarray(np.clip(a * 255 + .5, 0, 255).astype(np.uint8)).save(f, optimize=False, compress_level=6)


def numeros(nom):
    """Numero de finition de chaque pixel (rang dans finitions_ordre.txt), -1 ailleurs."""
    return np.round((np.asarray(Image.open(os.path.join(T, nom + "_finition.png")).convert("RGB"))[..., 0].astype(np.float32) - .5) / 2).astype(int) - 1


for L in LETTRES:
    nom, sortie = JEUX[L]; print("jeu", L, flush=True)
    if not os.path.exists(os.path.join(T, nom + "_couleur.png")):
        print("   absent"); continue
    fond = comble(nom); c0, orm0, ao, nor = lineaire(lis(nom + "_couleur")), lis(nom + "_orm"), lis(nom + "_ao", "L"), normale(nom); num = numeros(nom); est = lambda f: num == ORDRE.index(f); n = c0.shape[0]; peau = est("ventre_noir"); g = bruit(n, n, 300, 300, 4, 1) if peau.any() else None
    if est("mastic_porte").any():      # la peau cachee sous le mastic a une occlusion nulle et une teinte de crasse, qui bavaient hors du contour en tirets d'un texel : on y prolonge la peau visible, et de meme sur les bords du mastic
        P_ = np.load(os.path.join(T, nom + "_position.npy"))[::-1]; ma_ = est("mastic_porte"); pr_ = np.zeros(num.shape, bool); zo_ = ~ma_ & (num >= 0) & (np.abs(P_ - (P_[ma_].min(0) + P_[ma_].max(0)) / 2) < np.ptp(P_[ma_], axis=0) / 2 + .4).all(2); pr_[zo_] = cKDTree(P_[ma_]).query(P_[zo_], distance_upper_bound=.35, workers=4)[0] < .35
        for f_, z_ in ((est("soute_blanc"), pr_), (ma_, ma_)):
            ca_ = ndimage.binary_dilation(f_ & z_ & (ao < .80), np.ones((3, 3))) & f_ & z_; d_, i_ = ndimage.distance_transform_edt(~(f_ & ~ca_ & (ao > .5)), return_indices=True); ca_ &= d_ < 14
            for q_ in (ao, c0, orm0): q_[ca_] = q_[i_[0][ca_], i_[1][ca_]]
        del P_, zo_, d_, i_
    if nom == "train" and est("mastic_noir").any():      # plis de la pate noire posee au doigt, absents du modele : ajoutes a la carte de relief [P]
        ma_ = .12 if n >= 4096 else .17; F_ = PA.Feuille(T, nom, c0, orm0, ao, num, ORDRE); m_ = est("mastic_noir") & ~F_.vide; W_ = np.stack([PA.br(F_, m_, ma_ * 2, 2, 70 + i) for i in range(3)], -1); q_ = np.zeros(num.shape, np.float32); q_[m_] = PA.bruit3(F_.P[m_] + .45 * ma_ * W_[m_], ma_, 2, 74); gy_, gx_ = np.gradient(.141 * ma_ * (1 - np.abs(q_)))
        in_ = m_ & np.roll(m_, 1, 0) & np.roll(m_, -1, 0) & np.roll(m_, 1, 1) & np.roll(m_, -1, 1); v_ = nor[in_] * 2 - 1; v_[:, 0] -= np.clip(gx_[in_] / F_.px, -1.1, 1.1); v_[:, 1] -= np.clip(gy_[in_] / F_.px, -1.1, 1.1); nor[in_] = v_ / np.linalg.norm(v_, axis=1, keepdims=True) * .5 + .5; del F_, W_

    if nom == "roue":                                    # inscriptions de la jante et du flanc, repere rouge de glissement : dans la planche, donc a tous les niveaux [constat 25]
        p_ = np.load(os.path.join(T, nom + "_position.npy"))[::-1]; vd_ = p_.min(2) < -99; t_ = time.time(); r_ = PL.grave(np.stack([p_[..., 0], p_[..., 2], -p_[..., 1]], -1), num, ORDRE, nor, c0, orm0, K, vd_); print("   inscriptions : %d pixels de relief, %d de peinture rouge, %.0f s" % (*r_, time.time() - t_), flush=True); del p_

    def compose(teinte):
        """Couleur et rugosite finales : peau peinte dans la teinte voulue (meme noir ou meme blanc que le capot), puis patine."""
        c, orm = c0.copy(), orm0.copy()
        if peau.any():
            col, r, me = PEINTURE[teinte]; c[peau] = (np.array(col, np.float32) * (1 + .004 * g)[..., None])[peau]; orm[..., 1] = np.where(peau, r + .004 * g, orm[..., 1]); orm[..., 2] = np.where(peau, me, orm[..., 2])
        if not os.environ.get("NEUF"):
            t = time.time(); {"T": PA.jambe, "S": PA.soute, "R": PA.roue}[L](PA.Feuille(T, nom, c, orm, ao, num, ORDRE), K); print("   patine : %.0f s" % (time.time() - t), flush=True)
        return c, orm
    c, orm = compose("noir"); ecris(srgb(c), sortie, "ALBD", SORTIE, fond); ecris(comp(ao, orm), sortie, "COMP", SORTIE, fond); ecris(nor, sortie, "NORM", SORTIE, fond if L in "SR" else None)
    for s in {"T": ("COMP",), "S": ("COMP", "NORM"), "R": ()}[L]: demi(sortie, s, SORTIE)
    if peau.any():
        for teinte, dossier in (("blanc", BLANC), ("satin", NOIR)): c, orm = compose(teinte); ecris(srgb(c), sortie, "ALBD", dossier, fond); ecris(comp(ao, orm), sortie, "COMP", dossier, fond); demi(sortie, "COMP", dossier)
print("peinture terminee")
