# -*- coding: utf-8 -*-
"""Mesure nos matieres et celles du vrai 960 dans les memes zones de la video (images de matieres_video.py).
    python compare_matieres.py <dossier des images> nom1[,nom2...] [sortie.json]
Chaque zone est un rectangle de l'image de la video (refonte/outils/video_moteur, 1900 pixels de large). Chez nous, seuls comptent les pixels des pieces ou des matieres voulues, dans le meme rectangle un peu agrandi : une piece deplacee de quelques pixels ne fausse rien.
Nos images sont d'abord recalees en lumiere et en blanc sur le gros tube blanc du bati, qui sert de repere commun. Contraste : ecart entre les 5 % les plus clairs et les 5 % les plus sombres, divise par la valeur mediane.
Ecrit aussi zones_<vue>_<nom>.png : la photo et notre image cote a cote, rectangles dessines."""
import sys, os, json, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]; NOMS = sys.argv[2].split(",")
# vue, libelle, rectangle sur la photo, pieces chez nous (motif), matieres (motif, si la carte les donne)
Z = [("874", "blanc du bâti (repère)", (1640, 150, 1790, 215), "BATI", "peinture_blanche"),
     ("874", "blanc, bras fin", (1180, 300, 1330, 335), "BATI", "peinture_blanche"),
     ("874", "inox, coude gauche", (172, 690, 238, 775), "TUBES|VENTURI|PRELEV|RACCORD", "inox_tube"),
     ("874", "inox, gros tube", (1140, 555, 1470, 655), "TUBES|PRELEV", "inox_tube"),
     ("874", "inox, tube du haut", (520, 250, 760, 305), "TUBES|PRELEV", "inox_tube"),
     ("874", "plaque champagne", (425, 560, 472, 612), "VANNE|ACTION|BOITIER|PLAQUE", "champagne"),
     ("874", "boîtier champagne", (470, 452, 548, 498), "VANNE|ACTION|BOITIER", "champagne"),
     ("874", "gaine noire annelée", (780, 565, 950, 625), "GAINE", "tuyau_annele|silicone_gaine"),
     ("874", "gaine rouge", (770, 455, 890, 505), "GAINE|SILICONE|TUYAU", "manchon_rouge|silicone_rouge"),
     ("874", "ferrure verte", (112, 815, 178, 905), "FERRURE", "primaire_vert"),
     ("874", "poutre verte de la porte", (770, 75, 1450, 112), "PORTE", "primaire|olive|vert"),
     ("874", "ruban brun", (1368, 262, 1396, 325), "BATI|RUBAN|COLLIER", "ruban_brun"),
     ("874", "joint rouge, droite", (1692, 640, 1722, 1000), "JOINT", "silicone_rouge"),
     ("874", "joint rouge, gauche", (36, 600, 58, 900), "JOINT", "silicone_rouge"),
     ("874", "feuille gaufrée", (950, 1120, 1600, 1320), "CAISSON|ISOL|GAUFRE", ""),
     ("874", "alternateur", (1125, 470, 1200, 535), "ALTERN|EMBRAY|COMPRESS", "alu")]
try: Z = [tuple(z) for z in json.load(open(os.path.join(ICI, "zones_matieres.json"), encoding="utf-8"))]
except FileNotFoundError: json.dump(Z, open(os.path.join(ICI, "zones_matieres.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, 12.92 * c, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); LUM = np.array([.2126, .7152, .0722])


def mesure(P):
    """P : pixels (n, 3) entre 0 et 1, sRGB. Couleur moyenne et contraste."""
    y = P @ LUM * 255; q = np.percentile(y, (5, 50, 95)); return dict(rvb=[int(round(x)) for x in P.mean(0) * 255], contraste=round(float((q[2] - q[0]) / max(q[1], 1)), 2), n=len(P))


R = {}; police = ImageFont.truetype("arial.ttf", 20)
for vue in sorted({z[0] for z in Z}):
    photo = Image.open(os.path.join(ICI, "video_moteur", "v%s.png" % vue)).convert("RGB"); PH = np.asarray(photo, float) / 255; k0 = 1900 / PH.shape[1]
    for nom in NOMS:
        f = os.path.join(D, "%s_%s.png" % (vue, nom))
        if not os.path.exists(f): continue
        im = Image.open(f).convert("RGB"); I = np.asarray(im, float) / 255; c = np.load(os.path.join(D, "%s_%s_pieces.npz" % (vue, nom))); pc, ma, noms, fins = c["piece"], c["matiere"], c["noms"], c["finitions"]; ciel = pc >= len(noms); pc[ciel] = 0; ma[ciel | (len(fins) < 2)] = 0; k = 1900 / I.shape[1]; choix = {}
        for (v, lib, b, motif, mat) in Z:
            if v != vue: continue
            m = 34; x0, y0, x1, y1 = (int(round(t / k)) for t in (b[0] - m, b[1] - m, b[2] + m, b[3] + m)); s = (slice(max(y0, 0), y1), slice(max(x0, 0), x1)); q = np.isin(pc[s], [i for i, n in enumerate(noms) if i and re.search(motif, str(n))])
            if ma.any() and mat: q &= np.isin(ma[s], [i for i, n in enumerate(fins) if re.search(mat, str(n))])
            n = np.zeros(pc.shape, bool); n[s] = q; e = n.copy(); e[1:-1, 1:-1] = n[1:-1, 1:-1] & n[:-2, 1:-1] & n[2:, 1:-1] & n[1:-1, :-2] & n[1:-1, 2:]; choix[lib] = e if e.sum() > 40 else n      # sans le bord, melange a la piece voisine
        rep = next((l for l in choix if "repère" in l), None); g = np.ones(3); rep = os.environ.get("REPERE_" + vue, rep) if os.environ.get("REPERE_" + vue, rep) in choix else rep      # REPERE_874="blanc, bras fin" : autre zone blanche, si la premiere est fausse chez nous (0.7.0)
        if rep and choix[rep].sum() > 40:
            b = next(z[2] for z in Z if z[1] == rep); t = PH[int(b[1] / k0):int(b[3] / k0), int(b[0] / k0):int(b[2] / k0)].reshape(-1, 3); g = lin(np.median(t, 0)) / np.maximum(lin(np.median(I[choix[rep]], 0)), 1e-4)
        J = np.clip(srgb(lin(I) * g), 0, 1); print("%s %s : recalage sur le tube blanc x %.2f %.2f %.2f" % (vue, nom, *g))
        for (v, lib, b, motif, mat) in Z:
            if v != vue: continue
            r = R.setdefault(lib, {}); r["vrai"] = mesure(PH[int(b[1] / k0):int(b[3] / k0), int(b[0] / k0):int(b[2] / k0)].reshape(-1, 3)); r[nom] = mesure(J[choix[lib]]) if choix[lib].sum() > 40 else None
        a = photo.resize((950, int(950 * photo.height / photo.width))); b_ = Image.fromarray((J * 255).astype(np.uint8)).resize(a.size); T = Image.new("RGB", (1900, a.height)); T.paste(a, (0, 0)); T.paste(b_, (950, 0)); d = ImageDraw.Draw(T)
        for i, (v, lib, b, _, _) in enumerate([z for z in Z if z[0] == vue]):
            d.rectangle([t / 2 for t in b], outline=(255, 255, 0)); d.text((b[0] / 2 + 2, b[1] / 2), str(i + 1), fill=(255, 255, 0), font=police); e = np.argwhere(choix[lib])
            if len(e): y, x = np.median(e, 0) * k / 2; d.ellipse([950 + x - 4, y - 4, 950 + x + 4, y + 4], outline=(255, 255, 0)); d.text((950 + x + 5, y - 8), str(i + 1), fill=(255, 255, 0), font=police)
        T.save(os.path.join(D, "zones_%s_%s.png" % (vue, nom)))
        try: Image.fromarray((J * 255).astype(np.uint8)).save(os.path.join(D, "%s_%s_recale.png" % (vue, nom)))
        except OSError: pass
print("%-28s %-22s" % ("zone", "vrai 960") + "".join("%-24s" % n for n in NOMS)); ec = {n: [] for n in NOMS}
for lib, r in R.items():
    t = lambda m: "%3d,%3d,%3d  c %.2f" % (*m["rvb"], m["contraste"]) if m else "absente"; print("%-28s %-22s" % (lib, t(r["vrai"])) + "".join("%-24s" % t(r.get(n)) for n in NOMS))
    for n in NOMS:
        if r.get(n): ec[n].append((np.abs(np.subtract(r[n]["rvb"], r["vrai"]["rvb"])).mean(), abs(r[n]["contraste"] - r["vrai"]["contraste"])))
for n in NOMS:
    if ec[n]: print("ecart moyen %-12s : couleur %.1f niveaux sur 255, contraste %.2f, sur %d zones" % (n, *np.mean(ec[n], 0), len(ec[n])))
if len(sys.argv) > 3: json.dump(R, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
