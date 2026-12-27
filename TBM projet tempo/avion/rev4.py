W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
def patch(f, R):
    b = open(W + f, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n")
    for a, c in R:
        assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, c)
    open(W + f, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print("ok", f, len(R))
patch("src/fuselage/peindre_fus.py", [
    ("class Traits:\n", '''def demi_comp(a, peint):
    """moitie de la definition pour occlusion, rugosite, metal. Dans la peinture, le metal garde sa plus grande valeur : la moyenne laisserait un lisere clair au bord du gris metallise."""
    b = demi(a); h = a.shape[0] // 2; m = a[..., 2].reshape(h, 2, h, 2); p = peint.reshape(h, 2, h, 2).all((1, 3)); b[..., 2] = np.where(p, m.max((1, 3)), b[..., 2]); return b


class Traits:
'''),
    ("return np.clip(1.15 * g, .7 * px, 4 * px).astype(np.float32)", "return np.clip(1.5 * g, .9 * px, 5 * px).astype(np.float32)"),
    ('ecris(demi(comp(ao, orm)[fond]), sortie, "COMP", SORTIE); ', 'ecris(demi_comp(comp(ao, orm)[fond], pe[fond]), sortie, "COMP", SORTIE); '),
    ('ecris(demi(comp(ao, orm)[fond]), sortie, "COMP", BLANC)', 'ecris(demi_comp(comp(ao, orm)[fond], pe[fond]), sortie, "COMP", BLANC)')])
patch("src/fuselage/patine_fus.py", [
    ("marchepieds et seuils rayes par les chaussures ; moquette et bas des garnitures salis pres des portes ; gomme des degivreurs ternie, brillante la ou l'air l'essuie.\"\"\"",
     "marchepieds et seuils un peu rayes par les chaussures ; gomme des degivreurs ternie, brillante la ou l'air l'essuie. Cuirs, garnitures et moquette sont unis et propres sur toutes les photos de cabine : presque aucune salissure.\"\"\""),
    ("def _metaux(F):\n", "def _metaux(F, k=1.0):\n"),
    ('creux(F, F.est(f), .50, (.080, .045, .022), .68, 91, .35)', 'creux(F, F.est(f), .50 * k, (.080, .045, .022), .68, 91, .35)'),
    ('creux(F, m, .42, (.070, .062, .052), .60, 93, .5); rayures(F, m, 90, (.10, .9), (.70, .70, .70), .28, 1.0, 94, None, .45)', 'creux(F, m, .42 * k, (.070, .062, .052), .60, 93, .5); rayures(F, m, 90, (.10, .9), (.70, .70, .70), .28, 1.0, 94, None, .45 * k)'),
    ("def peau(F):\n", '''def _bois(F):
    """placage de noyer verni : fibres etirees dans la longueur, veines plus sombres et irregulieres."""
    m = F.est("bois_vernis")
    if not m.any(): return
    f = br(F, m, (.10, .10, 7.0), 3, 151); v = br(F, m, (.55, .55, 16.0), 3, 152); k = np.clip(1 + .16 * f, .5, 1.6) * (1 - .55 * marche(np.abs(np.sin(2.3 * v + .5 * f)), .80, .99)); F.c[m] *= k[m][:, None]


def _feutre(F):
    """feutre du coffre avant : gris chine, fibres claires et sombres melees [P] coffre d'un TBM 960."""
    m = F.est("garniture_grise") & (F.P[..., 2] > -97) & (F.P[..., 2] < -72)
    if not m.any(): return
    b = br(F, m, (.09, .09, .16), 2, 153); g = br(F, m, (.9, .9, 2.6), 3, 154); F.c[m] = np.clip(F.c[m] * .74 * (1 + .20 * b[m] + .05 * g[m])[:, None], .02, .6); F.orm[..., 1][m] = .92


def peau(F):
'''),
    ('voile(F, g, .05, 2.5, 131); creux(F, g, .50, (.080, .066, .048), .60, 132, 1.0); poussiere(F, g, .20, (.28, .24, .18), 133, 2.4)', 'voile(F, g, .03, 2.5, 131); creux(F, g, .24, (.100, .088, .070), .50, 132, 1.0); poussiere(F, g, .08, (.28, .24, .18), 133, 2.4)'),
    ('t = F.est("antiderapant"); poussiere(F, t, .40, (.20, .175, .135), 135, 1.1); F.teinte(t * np.clip(F.N[..., 1], 0, 1) * np.clip(-.1 + .5 * br(F, t, (.9, .9, .9), 4, 136), 0, 1) * .35, (.105, .098, .088), .80)',
     't = F.est("antiderapant"); poussiere(F, t, .16, (.12, .108, .090), 135, 1.1); F.teinte(t * np.clip(F.N[..., 1], 0, 1) * np.clip(-.1 + .5 * br(F, t, (.9, .9, .9), 4, 136), 0, 1) * .14, (.080, .075, .068), .80)'),
    ('n = F.est("garniture_claire", "garniture_grise", "garniture_noire"); voile(F, n, .04, 2.5, 137); creux(F, n, .30, (.12, .10, .075), .55, 138, 1.4)', '_cabine(F, 137)'),
    ('def cabine(F):\n    n = F.est("garniture_claire", "garniture_grise", "garniture_noire", "cadre_porte_gris", "plastique_blanc", "plastique_noir"); voile(F, n, .035, 3.0, 141); creux(F, n, .30, (.12, .10, .075), .52, 142, 1.6); _metaux(F)\n',
     '''def _cabine(F, g):
    """garnitures et plastiques : a peine un voile ; une trace d'ombre au fond des joints, dans le ton de la matiere (une crasse unique ferait des nuages clairs sur le noir)."""
    n = F.est("garniture_claire", "garniture_grise", "garniture_noire", "cadre_porte_gris", "plastique_blanc", "plastique_noir"); voile(F, n, .010, 3.0, g); creux(F, F.est("garniture_claire", "cadre_porte_gris", "plastique_blanc"), .10, (.26, .24, .20), .34, g + 1, 1.6); _bois(F); _feutre(F)


def cabine(F):
    _cabine(F, 141); _metaux(F, .35)
'''),
    ('s = F.est("cuir_clair", "cuir_noir"); voile(F, s, .07, 1.6, 143); creux(F, s, .42, (.075, .052, .032), .62, 144, 1.0); m = F.est("moquette")\n', 's = F.est("cuir_clair"); voile(F, s, .018, 1.6, 143); creux(F, s, .16, (.200, .150, .100), .36, 144, 1.0); voile(F, F.est("cuir_noir"), .015, 1.6, 147); m = F.est("moquette")\n'),
    ('F.c[m] *= (1 + .10 * np.clip(b[m], -2, 2))[:, None]; poussiere(F, m, .16, (.17, .15, .12), 146, 2.2)\n    _passage(F, ("moquette", "garniture_grise", "garniture_noire"), .8)', 'F.c[m] *= (1 + .05 * np.clip(b[m], -2, 2))[:, None]; poussiere(F, m, .05, (.10, .092, .080), 146, 2.2)\n    _passage(F, ("moquette",), .22)')])
