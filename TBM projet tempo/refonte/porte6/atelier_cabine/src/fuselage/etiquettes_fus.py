# -*- coding: utf-8 -*-
"""Planche unique des etiquettes et marquages du fuselage : TBM960_ETIQUETTES_ALBD.png, avec transparence, et la table des emplacements (etiquettes.json) lue par finaliser_fus.py.
python etiquettes_fus.py <dossier de travail> <dossier texture>"""
import sys, os, json, glob
sys.dont_write_bytecode = True
import numpy as np
from PIL import Image
from scipy import ndimage as ND

T, SORTIE = sys.argv[1], sys.argv[2]
NOIRCIR = ("keep_clean_g", "keep_clean_d", "numero_g", "numero_d", "pc_fermer_dehors")      # textes blancs poses a meme la peinture : noirs dans la livree blanche
BLANCHIR = ("pp_turn_to_open",)                                                                    # texte noir pose a meme la peinture : clair dans la livree toute noire
XML = "<BitmapConfiguration><BitmapSlot>MTL_BITMAP_DECAL0</BitmapSlot></BitmapConfiguration>"


def range_(L, cote, marge=6):
    """etageres : rend {nom: (x, y, l, h)} ou None si tout n'entre pas."""
    x = y = marge; h = 0; R = {}
    for n, (w, t) in sorted(L.items(), key=lambda q: (-q[1][1], q[0])):
        if x + w + marge > cote: x, y, h = marge, y + h + marge, 0
        if x + w + marge > cote or y + t + marge > cote: return None
        R[n] = (x, y, w, t); x += w + marge; h = max(h, t)
    return R


def principal():
    I = {os.path.basename(f)[:-4]: Image.open(f).convert("RGBA") for f in sorted(glob.glob(os.path.join(T, "decors", "*.png")))}; os.makedirs(SORTIE, exist_ok=True)
    if not I: I = {"vide": Image.new("RGBA", (64, 64), (255, 255, 255, 0))}
    for cote, mini in ((2048, .5), (4096, .02)):
        k = 1.0; R = None
        while k >= mini and R is None:
            R = range_({n: (max(4, round(i.width * k)), max(4, round(i.height * k))) for n, i in I.items()}, cote); k *= .96 if R is None else 1
        if R: break
    P = Image.new("RGBA", (cote, cote), (0, 0, 0, 0))
    for n, (x, y, w, h) in R.items(): P.paste(I[n].resize((w, h), Image.LANCZOS), (x, y))
    a = np.asarray(P).copy(); plein = a[..., 3] > 8; ix = ND.distance_transform_edt(~plein, return_distances=False, return_indices=True); a[..., :3] = a[..., :3][tuple(ix)] if plein.any() else 255      # couleur etalee sous la transparence : pas de lisere sombre
    def range_image(a, dossier):
        os.makedirs(dossier, exist_ok=True); f = os.path.join(dossier, "TBM960_ETIQUETTES_ALBD.png"); Image.fromarray(a).save(f, compress_level=6); open(f + ".xml", "w", encoding="utf-8", newline="\n").write(XML)
    range_image(a, SORTIE); b = a.copy()
    for n in [n for n in NOIRCIR if n in R]: x, y, w, h = R[n]; b[y - 3:y + h + 3, x - 3:x + w + 3, :3] = (20, 20, 22)
    range_image(b, os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE)) + ".BLANC_NEUTRE")); b = a.copy()
    for n in [n for n in BLANCHIR if n in R]: x, y, w, h = R[n]; b[y - 3:y + h + 3, x - 3:x + w + 3, :3] = (232, 232, 228)
    range_image(b, os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE)) + ".NOIR_INTEGRAL")); json.dump(dict(cote=cote, echelle=k, places=R), open(os.path.join(T, "etiquettes.json"), "w"), indent=0); print("%d etiquettes sur une planche de %d, echelle %.2f, %.0f px/in" % (len(R), cote, k, 300 * k))


def vitres():
    """teinte des hublots : une petite image unie, pour qu'une livree puisse la changer. Ardoise sombre, presque noire, comme sur F-HAHF et N961PG ; claire sur l'avion noir [M photos]."""
    for dossier, c in ((SORTIE, (40, 46, 56, 90)), (os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE)) + ".NOIR_INTEGRAL"), (226, 233, 231, 20))):
        f = os.path.join(dossier, "TBM960_HUBLOTS_ALBD.png"); Image.new("RGBA", (64, 64), c).save(f); open(f + ".xml", "w", encoding="utf-8", newline="\n").write(XML)


def immatriculation(texte="TBM960"):
    """image d'apercu pour Blender et la visionneuse (le simulateur ecrit lui-meme le texte) ; meme texte que atc_id dans aircraft.cfg."""
    from PIL import ImageDraw, ImageFont
    P, D = Image.new("L", (4096, 1024), 0), Image.new("L", (4096, 1024), 0); t = ImageFont.truetype("C:/Windows/Fonts/ARIALNB.TTF", 900); d = ImageDraw.Draw(P); b = d.textbbox((0, 0), texte, font=t); L = Image.new("L", (b[2] - b[0] + 8, b[3] - b[1] + 8), 0); ImageDraw.Draw(L).text((4 - b[0], 4 - b[1]), texte, font=t, fill=255)
    h = 800; w = min(3750, round(L.width * h / L.height * 1.12)); P.paste(L.resize((w, h), Image.LANCZOS), ((4096 - w) // 2, 112)); w = min(3180, w); D.paste(L.resize((w, h), Image.LANCZOS), ((4096 - w) // 2, 112)); a = np.asarray(P.resize((2048, 512), Image.LANCZOS)); q = np.full((512, 2048, 4), 255, np.uint8); q[..., 3] = a; Image.fromarray(q).save(os.path.join(SORTIE, "TBM960_IMMATRICULATION_APERCU_ALBD.png"))
    q[..., :3] = (8, 8, 9); Image.fromarray(q).save(os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE)) + ".BLANC_NEUTRE", "TBM960_IMMATRICULATION_APERCU_ALBD.png"))      # noire sur l'avion blanc, comme le demande livery.cfg
    noir = os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE)) + ".NOIR_INTEGRAL"); v = np.full((16, 64, 4), 255, np.uint8); v[..., 3] = 0; q[..., :3] = 255; q[..., 3] = np.asarray(D.resize((2048, 512), Image.LANCZOS))      # place vide : transparente ; sur la derive, le texte tient entre le bord d'attaque et le compensateur
    for d, im, n in ((SORTIE, v, "_DERIVE"), (noir, v, ""), (noir, q, "_DERIVE")): Image.fromarray(im).save(os.path.join(d, "TBM960_IMMATRICULATION%s_APERCU_ALBD.png" % n))      # avion noir : sur la derive au lieu des flancs


if __name__ == "__main__": principal(); immatriculation(); vitres()
