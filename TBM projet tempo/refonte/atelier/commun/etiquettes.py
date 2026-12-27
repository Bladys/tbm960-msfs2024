# -*- coding: utf-8 -*-
"""Planche unique des etiquettes et marquages d'une famille : <PREFIXE><FAMILLE>_ETIQUETTES_ALBD.png, avec transparence, et la table des emplacements (etiquettes.json) lue par finaliser.py.
python etiquettes.py <dossier de travail> <dossier texture>
FA.NOIRCIR / FA.BLANCHIR : images dont l'encre change dans les livrees blanche et noire (FA.VARIANTES) ; une encre de couleur (rouge, jaune) reste telle quelle.
FA.EFFACER : {peinture: images absentes de cette livree}.
FA.LUISANTES : images qui eclairent (pages d'ecran) : elles vont aussi dans <PREFIXE><FAMILLE>_ETIQUETTES_EMIS.png, moitie moins grande, noire partout ailleurs."""
import sys, os, json, glob
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemin, famille as FA
import numpy as np
from PIL import Image
from scipy import ndimage as ND

T, SORTIE = sys.argv[1], sys.argv[2]; PREFIXE = getattr(FA, "PREFIXE", "TBM960_"); FICHIER = "%s%s_ETIQUETTES_ALBD.png" % (PREFIXE, FA.NOM.upper()); XML = "<BitmapConfiguration><BitmapSlot>MTL_BITMAP_DECAL0</BitmapSlot></BitmapConfiguration>"


def range_(L, cote, marge=6):
    """etageres : rend {nom: (x, y, l, h)} ou None si tout n'entre pas."""
    x = y = marge; h = 0; R = {}
    for n, (w, t) in sorted(L.items(), key=lambda q: (-q[1][1], q[0])):
        if x + w + marge > cote: x, y, h = marge, y + h + marge, 0
        if x + w + marge > cote or y + t + marge > cote: return None
        R[n] = (x, y, w, t); x += w + marge; h = max(h, t)
    return R


def ecrit(a, dossier):
    os.makedirs(dossier, exist_ok=True); f = os.path.join(dossier, FICHIER); Image.fromarray(a).save(f, compress_level=6); open(f + ".xml", "w", encoding="utf-8", newline="\n").write(XML)


def principal():
    D = os.path.join(chemin.DOSSIER, "decors"); utiles = None; f = os.path.join(T, "decors.json")
    if os.path.exists(f): utiles = {d.get("image", d["nom"]) for d in json.load(open(f, encoding="utf-8"))}
    I = {os.path.basename(f)[:-4]: Image.open(f).convert("RGBA") for f in sorted(glob.glob(os.path.join(D, "*.png"))) if utiles is None or os.path.basename(f)[:-4] in utiles}
    manque = sorted((utiles or set()) - set(I)); print("images absentes :", manque) if manque else None
    if not I: I = {"vide": Image.new("RGBA", (64, 64), (255, 255, 255, 0))}
    for cote, mini in ((2048, .6), (4096, .02)):
        k = 1.0; R = None
        while k >= mini and R is None:
            R = range_({n: (max(4, round(i.width * k)), max(4, round(i.height * k))) for n, i in I.items()}, cote); k *= .96 if R is None else 1
        if R: break
    P = Image.new("RGBA", (cote, cote), (0, 0, 0, 0))
    for n, (x, y, w, h) in R.items(): P.paste(I[n].resize((w, h), Image.LANCZOS), (x, y))
    a = np.asarray(P).copy(); plein = a[..., 3] > 8; ix = ND.distance_transform_edt(~plein, return_distances=False, return_indices=True); a[..., :3] = a[..., :3][tuple(ix)] if plein.any() else 255      # couleur etalee sous la transparence : pas de lisere sombre
    ecrit(a, SORTIE); BASE = os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE)))
    for suf, teinte in getattr(FA, "VARIANTES", ()):
        L = {"blanc": (getattr(FA, "NOIRCIR", ()), (20, 20, 22)), "satin": (getattr(FA, "BLANCHIR", ()), (232, 232, 228))}.get(teinte)
        ote = [n for n in getattr(FA, "EFFACER", {}).get(teinte, ()) if n in R]
        if not (L and L[0]) and not ote: continue
        b = a.copy()
        for n in (L[0] if L else ()):
            if n in R: x, y, w, h = R[n]; z = b[y - 3:y + h + 3, x - 3:x + w + 3]; q = z[..., :3].astype(int); z[..., :3] = np.where((q.max(-1) - q.min(-1) < 60)[..., None], np.array(L[1], np.uint8), z[..., :3])
        for n in ote: x, y, w, h = R[n]; b[y - 3:y + h + 3, x - 3:x + w + 3, 3] = 0
        ecrit(b, BASE + suf)
    luit = [n for n in getattr(FA, "LUISANTES", ()) if n in R]
    if luit:
        e = np.zeros((cote, cote, 3), np.uint8)
        for n in luit: x, y, w, h = R[n]; e[y:y + h, x:x + w] = (a[y:y + h, x:x + w, :3].astype(float) * a[y:y + h, x:x + w, 3:] / 255).astype(np.uint8)
        f = os.path.join(SORTIE, FICHIER.replace("_ALBD", "_EMIS")); Image.fromarray(e).resize((cote // 2, cote // 2), Image.LANCZOS).save(f, compress_level=6); open(f + ".xml", "w", encoding="utf-8", newline="\n").write(XML.replace("DECAL0", "EMISSIVE")); print("images luisantes :", luit)
    json.dump(dict(cote=cote, echelle=k, places=R), open(os.path.join(T, "etiquettes.json"), "w"), indent=0); print("%d etiquettes sur une planche de %d, echelle %.2f" % (len(R), cote, k))


if __name__ == "__main__": principal()
