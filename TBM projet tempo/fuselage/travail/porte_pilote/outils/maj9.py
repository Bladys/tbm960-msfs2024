from rempl import rempl
# ---- 20 : tole, caisson, joint tubulaire (demi-axes mesures sur la bande redressee de n330), fixations
rempl("20_porte.py", [
 ('maille=(1.7, 3.8), biseau=.02, fin="fuselage_ext", fin_dos="peinture_noire", fin_chant="peinture_noire", bord=(1.2, 3.2))', 'maille=(2.1, 4.6), biseau=.02, fin="fuselage_ext", fin_dos="peinture_noire", fin_chant="peinture_noire", bord=(1.3, 3.6))'),
 ("VIS_DOREES = [(87.23, -.70), (93.48, -.70), (98.64, -1.06)", "VIS_DOREES = [(87.23, -.70), (98.64, -1.06)"),
 ("    s = pas_s(pas=3.2); h = ch(s); dc = d_tube(s); db = d_bride(s);", "    s = pas_s(pas=3.4, tol=.024, fin=.6); h = ch(s); dc = d_tube(s); db = d_bride(s);"),
 ('''    a = np.linspace(0, 2 * PI_, 9, endpoint=False); PR = np.stack([np.broadcast_to(-.36 + .30 * np.cos(a), (n, 9)), dc[:, None] + .28 * np.sin(a)], 2)''',
  '''    s = pas_s(pas=3.2, tol=.018, fin=.55); n = len(s); dc = d_tube(s); a = np.linspace(0, 2 * PI_, 8, endpoint=False) + PI_ / 8; PR = np.stack([np.broadcast_to(-.37 + .315 * np.cos(a), (n, 8)), dc[:, None] + .295 * np.sin(a)], 2)'''),
 ('vis = revolution([(-.02, .185), (.014, .18), (.02, .135), (.075, .115), (.10, .05), (.085, 0)], 9, "cadmium_jaune", seuil=50)', 'vis = revolution([(-.02, .185), (.014, .18), (.02, .13), (.085, .10), (.095, 0)], 8, "cadmium_jaune", seuil=50)')])
# ---- 30 : encadrement
rempl("30_cadre.py", [
 ("riv = revolution([(-.012, r), (.022, r * .92), (.045, r * .55), (.052, 0)], 6,", "riv = revolution([(-.012, r), (.030, r * .74), (.050, 0)], 6,"),
 ("    s = pas_s(pas=3.2, plus=en); h = ch(s); P0 = habit(s)[:, 0]", "    s = pas_s(pas=3.4, tol=.02, plus=en, fin=.55); h = ch(s); P0 = habit(s)[:, 0]"),
 ("    s = pas_s(pas=3.2); h = ch(s); D0 = -.10 - 1.13 * h; k = np.where(", "    s = pas_s(pas=3.2, tol=.018, fin=.55); h = ch(s); D0 = -.10 - 1.13 * h; k = np.where("),
 ("s = pas_s(a, b, pas=pas); return file_(s, retour(habit(s)", "s = pas_s(a, b, pas=pas, tol=.02, fin=.55); return file_(s, retour(habit(s)")])
# ---- 40 : boite de la poignee exterieure, bague
rempl("40_poignee.py", [
 ('c2 = contour_levier(.075); c3 = contour_levier(.115); b = extrusion(stade(STADE[0] + .30, STADE[1] + .30, cx=CX_POI), -.115, -.075, trous=[c2], fin="peinture_noire") + extrusion(c3, -.70, -.095, trous=[c2], fin="noir_mat") + extrusion(c3, -.74, -.68, fin="noir_mat") + tige(-.69, -.42, .30, 18, "acier_phosphate", .03)',
  'c2 = contour_levier(.075)[::2]; b = extrusion(stade(STADE[0] + .30, STADE[1] + .30, cx=CX_POI, n=9), -.115, -.075, trous=[c2], fin="peinture_noire") + gobelet(c2, -.70, -.080, "noir_mat") + tige(-.69, -.42, .30, 14, "acier_phosphate", .03)'),
 ('(.012, .245), (-.012, .236)], 28, "chrome", ferme=True) + revolution([(-.09, 0), (-.09, .22), (-.012, .232), (.004, .222), (.004, .0)], 24, "bronze")', '(.012, .245), (-.012, .236)], 24, "chrome", ferme=True) + revolution([(-.012, .24), (.004, .222), (.004, .0)], 20, "bronze")'),
 ('nom="PP_POIGNEE_BOITE", os_=PP, atlas="D", densite=1.2,', 'nom="PP_POIGNEE_BOITE", os_=PP, atlas="D", densite=1.2, ouvert=1,')])
# ---- 45 : phare
rempl("45_phare.py", [
 ('''ct = lambda j: X.rect(w + 2 * j, h + 2 * j, ra + j, pas=22.5)
    p = extrusion(ct(.16), -.115, -.072, trous=[ct(-.03)], fin="phare_fond") + extrusion(ct(.02), -1.12, -.10, trous=[ct(-.03)], fin="phare_fond") + extrusion(ct(.02), -1.17, -1.10, fin="phare_fond") ''',
  '''ct = lambda j: X.rect(w + 2 * j, h + 2 * j, ra + j, pas=30)
    p = extrusion(ct(.16), -.115, -.072, trous=[ct(-.03)], fin="phare_fond") + gobelet(ct(-.03), -1.115, -.08, "phare_fond") '''),
 ("(-.83, 0)], 20, \"phare_optique\"", "(-.83, 0)], 18, \"phare_optique\""),
 ("(-.78, 0)], 7, \"phare_corps\")", "(-.78, 0)], 6, \"phare_corps\")"),
 ('v = T.vis_fraisee(.25, "vis_peinte")', 'v = T.vis_fraisee(.25, "vis_peinte", n=12)'),
 ('nom="PP_PHARE", os_=PP, atlas="D", densite=1.4,', 'nom="PP_PHARE", os_=PP, atlas="D", densite=1.4, ouvert=1,')])
rempl("35_charnieres.py", [('v = T.vis_fraisee(.31, "visserie")', 'v = T.vis_fraisee(.31, "visserie", n=12)')])
# ---- 10 : godet ouvert (parois et fond vus de l'interieur seulement)
t = open("blocs/10_base.py", encoding="utf8").read(); t = t.rstrip("\n") + '''


def gobelet(C, z0, z1, fin, trou=None):
    """creux borgne vu de l'interieur : paroi de z0 (fond) a z1 (ouverture) et fond, normales vers le vide ; trou : ouverture laissee dans le fond"""
    C = [tuple(q) for q in C]; C = C if aire(C) > 0 else C[::-1]; m = len(C); p = Piece(); V = [(x, y, z0) for x, y in C] + [(x, y, z1) for x, y in C]; F_, U, a = [], [], 0.0
    for i in range(m):
        j = (i + 1) % m; l = math.dist(C[i], C[j]); F_.append((j, i, m + i, m + j)); U.append([(6000 + a + l, 0), (6000 + a, 0), (6000 + a, z1 - z0), (6000 + a + l, z1 - z0)]); a += l
    p.ajoute(V, F_, U, fin); e = extrusion(C, z0 - 1.0, z0, trous=[trou] if trou else [], fin=fin); n = m + (len(trou) if trou else 0); k = [i for i, f in enumerate(e.f) if all(v < n for v in f)]; f = Piece(); f.v = e.v; f.f = [e.f[i] for i in k]; f.uv = [e.uv[i] for i in k]; f.m = [fin] * len(k); return p + X.propre(f)
'''
compile(t, "10", "exec"); open("blocs/10_base.py", "w", encoding="utf8", newline="\n").write(t)
# ---- 70
rempl("70_details.py", [
 ("return revolution([(-.08, r - .05), (.05, r), (.14, r - .03), (.19, r - .12), (.19, t + .17), (.14, t + .05), (.04, t), (-.12, t), (-.12, 0)], 36, \"joint_blanc\", seuil=42, fins=[\"joint_blanc\"] * 7 + [\"grille\"]).T(M)",
  "return revolution([(-.08, r - .03), (.09, r - .01), (.17, r - .08), (.19, r - .18), (.18, t + .14), (.10, t + .015), (-.12, t), (-.12, 0)], 32, \"joint_blanc\", seuil=42, fins=[\"joint_blanc\"] * 6 + [\"grille\"]).T(M)"),
 ("r = h / 2 - .011 if r is None else r; c = X.rect(l - .02, h - .02, r, pas=30); return extrusion(c, -prof + .012, -.012, trous=[X.rect(l - .075, h - .075, r - .02, pas=30)], fin=\"noir_mat\") + extrusion(c, -prof + .004, -prof + .03, trous=[X.rect(fond[0], fond[1], .04, cy=fond[2], pas=45)] if fond else [], fin=\"noir_mat\")",
  "r = h / 2 - .036 if r is None else r - .02; return gobelet(X.rect(l - .07, h - .07, max(r, .02), pas=36), -prof + .03, -.012, \"noir_mat\", X.rect(fond[0], fond[1], .04, cy=fond[2], pas=90) if fond else None)"),
 ('X.bloc(X.enveloppe([(*p, r), (*q, s)], 12), -e, e, ch, "acier_poli")', 'X.bloc(X.enveloppe([(*p, r), (*q, s)], 10), -e, e, ch, "acier_poli")'),
 ('X.bloc(cercle(*a, .175, 16), -.092, .092, .015, "acier_poli") + tige(-.135, .135, .07, 10, "visserie", .01)', 'X.bloc(cercle(*a, .175, 12), -.092, .092, .015, "acier_poli") + tige(-.135, .135, .07, 6, "visserie", .01)'),
 ('fin="visserie", empreinte="croix", h=.012, prof=.06, n=12)', 'fin="visserie", empreinte="croix", h=.012, prof=.06, n=10)'),
 ("(.012, .40), (.012, 0)], 22, \"plastique_noir\"", "(.012, .40), (.012, 0)], 20, \"plastique_noir\""),
 ("n = _n([.15, .97, .1]); vo = vo + T.vis_fraisee(d=.36, fin=\"garniture_grise\", h=.02, prof=.05, n=12)", "n = _n([.15, .97, .1]); vo = vo + T.vis_fraisee(d=.36, fin=\"garniture_grise\", h=.02, prof=.05, n=10)"),
 ("fin=\"visserie\", h=.03, prof=.06, n=12).T(rep_sur(f_bas, (18.5, -1.68, -118.22)", "fin=\"visserie\", h=.03, prof=.06, n=10).T(rep_sur(f_bas, (18.5, -1.68, -118.22)")])
print("ok")
