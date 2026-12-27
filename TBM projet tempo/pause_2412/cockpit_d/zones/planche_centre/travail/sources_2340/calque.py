# -*- coding: utf-8 -*-
"""calque.py : cercles d'un bouton (rayon, hauteur) projetes sur les photos d'origine, agrandies. Sert a regler rayons et hauteurs."""
from redresse import *
import essai, bandeau as BA
from PIL import ImageDraw
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/travail/ref/"; G = I
F = dict(E="01b_planche_FHAHF_plein_jour.jpg", A="01c_planche_FHAHF_en_vol.jpg", D="01a_planche_FWWRJ_sol_ecrans_allumes.jpg", N="04a_bandeau_haut_en_vol.png")


def cercle(k, u, v, r, h, n=72, plan="bandeau"):
    a = np.linspace(0, 2 * np.pi, n + 1); return proj(CAM[k], H2P(pt(plan, -(u + r * np.cos(a)) / 25.4, v + r * np.sin(a), h)))


def vue(k, u, v, C, cote=560, demi=13, haut=17, plan="bandeau", dec=(0, 0)):
    """C : liste de (rayon, hauteur, couleur) ; dec : decalage en pixels de la photo."""
    im = Image.open(G + F[k]).convert("RGB"); B = np.vstack([cercle(k, u, v, demi, h, plan=plan) for h in (0, haut)]); a0, b0 = np.floor(B.min(0)).astype(int); a1, b1 = np.ceil(B.max(0)).astype(int); cr = im.crop((a0, b0, a1, b1)); s = cote / max(cr.size); a = np.asarray(cr.resize((int(cr.width * s), int(cr.height * s)), Image.LANCZOS), np.float32) / 255; a = np.clip(a / max(np.percentile(a, 99), .05), 0, 1) ** .75; o = Image.fromarray((a * 255).astype(np.uint8)); d = ImageDraw.Draw(o)
    for r, h, c in C: d.line([tuple((q - (a0, b0) + dec) * s) for q in cercle(k, u, v, r, h, plan=plan)], fill=c, width=1)
    return o


if __name__ == "__main__":
    L = ["CEN_022", "CEN_023", "CEN_024", "CEN_026"]; K = "EAND"; o = Image.new("RGB", (4 * 570, 4 * 570), (90, 0, 0))
    for i, c in enumerate(L):
        x, y, D, hb = BA.BOUTONS[c]; u, v = BA.X_(x), BA.V_(y); z = BA.ZG
        for j, k in enumerate(K):
            try: q = vue(k, u, v, [(D / 2, z, (255, 60, 60)), (8.25, z + 3.2, (255, 220, 0)), (8.02, z + hb - 1.1, (0, 255, 0)), (6.95, z + hb, (0, 220, 255))])
            except Exception as ex: print(c, k, ex); continue
            o.paste(q, (i * 570, j * 570))
    o.save(Z + "calque.png"); print(o.size)
