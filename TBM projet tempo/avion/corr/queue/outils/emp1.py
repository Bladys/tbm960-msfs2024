f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/queue/src/fuselage/pieces_fus_empennage.py"
s = open(f, encoding="utf-8", newline="").read(); assert "\r" not in s
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
# 1. pied de derive : la levre du rang noye suit son rang, elle n'est plus relevee a 28
r("A.append([(x, y, a), (x - .06, h, a + .01)] + [((rn + JEU_NEZ) * sn(f), h, c + OBL * (rn + JEU_NEZ) * cs(f)) for f in fi] + [(-(x - .06), h, a + .01), (-x, y, a)])",
  "A.append([(x, y, a), (x - .06, y, a + .01)] + [((rn + JEU_NEZ) * sn(f), h, c + OBL * (rn + JEU_NEZ) * cs(f)) for f in fi] + [(-(x - .06), y, a + .01), (-x, y, a)])      # la levre suit son rang : relevee avec le fond, elle vrillait la peau du pied")
# 2. arete dorsale : rangs deux fois plus serres vers la derive, et trois de plus avant la pointe
r("-303.3, -305.0, -306.5, -308.1, float(ba_derive(47.2))); n = len(ap);",
  "-303.3, -305.0, -306.5, -308.1, float(ba_derive(47.2))); k = lie(np.arange(17), np.arange(17, 22, .5), 22, 22.35, 22.65, 22.85, 23); ap = S.pchip(np.arange(24.0), ap)(k); n = len(ap);")
r("    yq[j + 1:j + 5] = (33.8, 37.2, 40.4, 43.3); yq[j + 5:] = (45.6, 47.2); aq[j + 1:] = depart(yq[j + 1:]);",
  "    yq[j:] = S.pchip(np.arange(7.0), np.array([30.5, 33.8, 37.2, 40.4, 43.3, 45.6, 47.2]))(k[j:] - 17); aq[j + 1:] = depart(yq[j + 1:]);")
# 3. boudin de derive uni, comme sur F-HAHF : ni raccord d'air ni pieces de collage
r("return q + raccords_boudin()", "return q      # uni, comme sur F-HAHF, dont la livree est reproduite ; le raccord d'air et les pieces de collage des deux bouts n'existent que sur d'autres avions (N14NX, N330KT)")
i = s.index("def raccords_boudin():"); j = s.index("def pieces():"); assert 0 < j - i < 3000; s = s[:i] + s[j:]
r("Boudin de dégivrage de la dérive, avec son raccord d'air : il gonfle pour casser la glace", "Boudin de dégivrage de la dérive : il gonfle pour casser la glace")
r('# ================================================================== ferrures, raccords\n', '# ================================================================== ferrures\n')
# 4. detecteur de givre noir
r('"anodise_gris", fins=["anodise_gris", "inox_poli", "inox_poli", "inox_poli", "anodise_gris"]) + plaque(C2', '"noir_satin") + plaque(C2')
r('plaque(C, .10, 2.05, f, "noir_satin", r=.02, dos=False, fin_haut="inox")', 'plaque(C, .10, 2.05, f, "noir_satin", r=.02, dos=False)')
r('(2.96, .10), (3.01, .055), (3.03, 0)], 16, "inox", seuil=50); r =', '(2.96, .10), (3.01, .055), (3.03, 0)], 16, "acier_sombre", seuil=50); r =')
r('"""détecteur de givre, à droite de la dérive : embase ronde, mât profilé noir, sonde vibrante."""', '"""détecteur de givre, à droite de la dérive : embase ronde, mât profilé et sonde vibrante, tout noir [M F-HAHF, N961PG]."""')
# 5. vis du tablier et vis de racine
r('Sur(tb).flanc(26.6, -360.6, 1))', 'Sur(tb).flanc(26.92, -360.6, 1))      # tablier : tête entière au-dessus du toit (y 26,55) [M F-HAHF]')
r('return repete(vis_q(.48, "visserie", 12, True, "alu_brosse"), Sur(*p)', 'return repete(vis_q(.48, "visserie", 12, True, "alu_brosse", creux=.045), Sur(*p)')
# 6. vis cruciformes : couronnes et empreinte dans des ilots a part ; empreinte en creux a la demande
r('def vis_q(d=.50, fin="visserie", n=14, cuvette=True, bague=None, cone=None):', 'def vis_q(d=.50, fin="visserie", n=14, cuvette=True, bague=None, cone=None, creux=0.0):')
r("cone : rondelle conique, part du rayon où commence la tête.\"\"\"", "cone : rondelle conique, part du rayon où commence la tête ; creux : profondeur de l'empreinte, 0 : à fleur. Les couronnes minces sont déroulées et l'empreinte a son propre îlot : peintes avec la tête, elles bavaient l'une sur l'autre (texels de .06 po).\"\"\"")
r("Fa.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i)); U.append([(V[q][0], V[q][1] + (3 if k == 0 else 0)) for q in Fa[-1]]); M.append(\"fond_vis\" if k == 2 else bague or fin)",
  "Fa.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i)); l, e = 2 * np.pi * R[k][0] / n, math.dist(R[k], R[k + 1]); U.append([(V[q][0], V[q][1] + (3 if k == 0 else 0)) for q in Fa[-1]] if R[k][0] - R[k + 1][0] > .05 * d else [(3 + 6 * k + i * l, 0), (3 + 6 * k + (i + 1) * l, 0), (3 + 6 * k + (i + 1) * l, e), (3 + 6 * k + i * l, e)]); M.append(\"fond_vis\" if k == 2 else bague or fin)")
r("    for lots, fi, idx in ((", "    if creux:      # parois et fond de l'empreinte\n        V += [(.85 * x, .85 * y, z - creux) for x, y in E]\n        for i in range(12): j = (i + 1) % 12; Fa.append((e + i, e + j, e + 12 + j, e + 12 + i)); U.append([(20 + .08 * i, 0), (20.08 + .08 * i, 0), (20.08 + .08 * i, creux), (20 + .08 * i, creux)]); M.append(\"fond_vis\")\n    for lots, fi, idx in ((")
r('([[Vector((x, y, 0)) for x, y in E]], "fond_vis", [e + i for i in range(12)])):', '([[Vector((x, y, 0)) for x, y in E]], "fond_vis", [e + (12 if creux else 0) + i for i in range(12)])):')
r("U.append([V[i][:2] for i in g]); M.append(fi)", "U.append([(V[i][0] + (16 if fi == \"fond_vis\" else 0), V[i][1]) for i in g]); M.append(fi)")
open(f, "w", encoding="utf-8", newline="").write(s); print("ecrit", len(s))
