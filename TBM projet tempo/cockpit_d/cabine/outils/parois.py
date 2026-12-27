# Points lus sur les photos calees, croises avec les parois du modele (garnitures hautes, bas de paroi, plafond). Repere H, pouces.
import json, sys, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/outils")
import cale as K
from mesures import C, S, surA, surX, surY
def maille(*noms):
    V, I, n = [], [], 0
    for m in noms:
        v = K.Z[m + "|v"].astype(float); i = K.Z[m + "|i"].reshape(-1, 3).astype(int); V.append(v); I.append(i + n); n += len(v)
    return np.concatenate(V), np.concatenate(I)
def coupe(c, uv, M):
    v, t = M; o = c[:3]; d = K.rayon(c, uv)[0]; a, b, e = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; e1, e2 = b - a, e - a; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-9; f = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = o - a; u = f * (s * h).sum(1); q = np.cross(s, e1); w = f * (q @ d); l = f * (e2 * q).sum(1); m = ok & (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6) & (l > 3)
    return None if not m.any() else o + d * l[m].min()
if __name__ == "__main__":
    noms = [k[:-2] for k in K.Z.files if k.endswith("|v")]; print([n for n in noms if n.startswith("CABINE") or "PORTE" in n][:60])
    G = maille(*[n for n in ("CABINE_GARNI_HAUT_G", "CABINE_MUR_BAS_G", "CABINE_PLAFOND") if n in noms]); D = maille(*[n for n in ("CABINE_GARNI_HAUT_D", "CABINE_MUR_BAS_D", "CABINE_PLAFOND") if n in noms])
    for cote, M, k, pts in [
        ("gauche", G, "M1", {"trappe O2 G av haut": (708, 214), "trappe O2 G ar haut": (765, 232), "trappe O2 G ar bas": (697, 278), "trappe O2 G av bas": (664, 276), "CLOSE DOOR": (584, 502), "non-fumeur": (631, 531), "poignee av": (468, 660), "poignee ar": (252, 845), "trou 1": (521, 636), "trou 2": (491, 663), "trou 3": (530, 682), "trou 4": (500, 704), "trou 5": (149, 930),
                             "porte bord av haut": (690, 212), "porte bord av y450": (548, 450), "porte bord av bas": (560, 612), "bord haut porte": (300, 100), "commande teinte F3": (307, 673), "jonc ceinture av": (640, 555), "jonc ceinture F1": (717, 517)}),
        ("gauche M2", G, "M2", {"trappe O2 G av haut": (1220, 319), "trappe O2 G ar haut": (1180, 333), "trappe O2 G ar bas": (1268, 392), "trappe O2 G av bas": (1326, 383), "CLOSE DOOR": (1370, 637), "porte haut av": (1160, 357), "porte ar haut": (1068, 393), "porte av bas": (1318, 715), "poignee av": (1257, 645), "poignee ar": (1203, 612), "commande teinte F1": (1498, 705), "jonc F1": (1400, 760)}),
        ("droite", D, "M1", {"jonc av": (1226, 515), "accoudoir D av haut": (1228, 594), "accoudoir D ar bas": (1335, 688), "tablette fixe av": (1313, 608), "tablette fixe ar": (1640, 840), "commande teinte R3": (1520, 595), "issue joint bas ar": (1345, 600), "issue joint y400": (1343, 420)}),
        ("droite M4", D, "M4", {"issue joint ar haut": (575, 0), "issue joint ar y300": (680, 300), "issue joint ar bas": (715, 565), "issue joint av bas": (268, 562), "issue joint av y300": (170, 270), "cadre R4 ar bas": (1690, 520), "ceinture entre R2 et R3": (640, 562), "ceinture R4": (1500, 565), "tablette fixe av": (720, 562), "tablette fixe ar": (1240, 562), "accoudoir int. haut": (300, 680), "accoudoir ar. haut": (1300, 690), "R3 commande": (988, 465), "R2 commande": (505, 465), "R4 commande": (1498, 465), "etiquette table": (828, 552)}),
        ("droite M3", D, "M3", {"tablette fixe av": (835, 455), "tablette fixe ar": (1190, 550), "gobelet": (1006, 500), "patte metal": (1195, 553), "accoudoir ar av": (1113, 622), "accoudoir ar ar": (1425, 742), "arche av bas": (1530, 640)})]:
        print("==", cote)
        for n, uv in pts.items():
            p = coupe(np.array(C[k]), np.array(uv) / S, M); print("   %-24s %s" % (n, None if p is None else p.round(1)))
    print("tablette fixe (y 9.5), bord cote couloir :", [surY("M1", uv, 9.5).round(1)[[0, 2]].tolist() for uv in ((1312, 605), (1390, 672), (1392, 700), (1440, 740), (1500, 772), (1560, 800), (1640, 845))])
    print("table ouverte (y 9.2) :", [surY("M4", uv, 9.2).round(1)[[0, 2]].tolist() for uv in ((752, 573), (1155, 583), (1240, 690), (665, 683), (950, 572), (950, 690))], [surY("M3", uv, 9.2).round(1)[[0, 2]].tolist() for uv in ((676, 495), (835, 455), (1083, 543), (960, 612), (950, 492), (793, 545))])
    print("plafond : fentes", [surY("M1", uv, 31.5).round(1)[[0, 2]].tolist() for uv in ((958, 143), (958, 161), (935, 143), (982, 143))], "bouche ar", [surY("M1", uv, 30.9).round(1)[[0, 2]].tolist() for uv in ((612, 105), (758, 95), (1168, 85), (1315, 105))])
    print("boite sous la table (x -21.5) :", [surX("M4", uv, -21.5).round(1)[[1, 2]].tolist() for uv in ((740, 760), (972, 760), (972, 868), (975, 760), (1080, 845), (740, 965), (1140, 965))])
    print("plancher (y -15.6) :", [surY("M4", uv, -15.6).round(1)[[0, 2]].tolist() for uv in ((740, 990), (1140, 990), (800, 1100))], "moquette : coutures", [surY("M3", uv, -15.6).round(1)[[0, 2]].tolist() for uv in ((375, 990), (470, 930), (560, 870))])
