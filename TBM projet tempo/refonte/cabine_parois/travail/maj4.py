B = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/cabine_parois/src/"
def rem(f, L):
    s = open(B + f, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    open(B + f, "w", encoding="utf-8", newline="\n").write(s); compile(s, f, "exec") if f.startswith(("pieces", "dessins")) else None
rem("pieces_fus_cabine_parois.py", [
 # points inutilises retires
 ('''        o = T._objet(nom, s.tout(), s.F, np.concatenate(s.N), np.concatenate(s.U), s.M); o["ouvert"] = 1; o["part1"] = part; return o''',
  '''        V = s.tout(); g = np.zeros(len(V), bool); g[[i for f in s.F for i in f]] = True; r = np.cumsum(g) - 1          # sans les points qu'aucune face n'utilise
        o = T._objet(nom, V[g], [tuple(int(r[i]) for i in f) for f in s.F], np.concatenate(s.N), np.concatenate(s.U), s.M); o["ouvert"] = 1; o["part1"] = part; return o'''),
 # bord du panneau central plus vif ; joint avant plus mince
 ("A = Amas(); f, nu = plafond_f(y_pan); r = .40; b0", "A = Amas(); f, nu = plafond_f(y_pan); r = .27; b0"),
 ("for x, h in ((0, 0), (.15, -.010), (.27, -.035), (.355, -.078), (.395, -.125), (.392, -.165), (.35, -.195))]", "for x, h in ((0, 0), (.115, -.010), (.200, -.042), (.248, -.092), (.265, -.150), (.250, -.195))]"),
 ("Y0 = [(-172.5, 33.18), (-170.9, 33.15), (-167, 33.08),", "Y0 = [(-172.5, 33.11), (-170.9, 33.09), (-167, 33.05),"),
 # ruban lumineux : profil visible, pose sur la garniture au ras du panneau
 ('''    """un ruban de diodes de chaque cote du panneau central : il ferme l'espace entre le bord du panneau et la garniture qu'il eclaire [P] Daher"""''',
  '''    """un ruban de diodes de chaque cote du panneau central [P] Daher, N960MR : le diffuseur ferme l'espace au-dessus du bord du panneau, puis longe la garniture sur 7 mm ; c'est la ligne claire qu'on voit de toute la cabine"""'''),
 ('''        R = np.stack([np.stack([c * (x_b(a) + dx), y_b(a) + y, a], 1) for dx, y in ((-.035, z), (.03, .55 * z + .45 * (e - .02)), (.10, np.maximum(e - .012, z + .02)))]);''',
  '''        g = lambda dx: CA.y_toit(x_b(a) + dx, a, _fond(a)) - y_b(a); R = np.stack([np.stack([c * (x_b(a) + dx), y_b(a) + y, a], 1) for dx, y in ((-.035, z), (.30, g(.30) - .035), (.56, g(.56) - .040), (.60, g(.60) + .02))]);'''),
 ("        for i in range(2):\n            for j in range(n - 1): q = (i * n + j,", "        for i in range(3):\n            for j in range(n - 1): q = (i * n + j,"),
 ('''    a = np.asarray(a, float); D = ipl(a, [(-263, -3.15), (-242.5, -3.15), (-242.2, -2.98), (-238.6, -3.02), (-238.2, -2.6), (-170, -2.6)]); return CA.y_toit(x_b(a) + .10, a, D) - y_b(a)''',
  '''    a = np.asarray(a, float); return CA.y_toit(x_b(a) + .10, a, _fond(a)) - y_b(a)'''),
 ('''def _ecart(a):''', '''_fond = lambda a: ipl(a, [(-263, -3.15), (-242.5, -3.15), (-242.2, -2.98), (-238.6, -3.02), (-238.2, -2.6), (-170, -2.6)])          # profondeur de la surface qui passe au-dessus du bord du panneau : garniture, arche, paroi de soute


def _ecart(a):'''),
 # bouches, plafonniers, coupelles : memes formes, moins de facettes cachees
 ("p = revolution([(-.10, R_V), (.028, R_V), (.052, 1.895), (.055, 1.835), (.040, 1.745), (-.004, 1.715)], q(40), \"noir_brillant\", fins=[\"alu_brosse\", \"alu_brosse\", \"noir_brillant\", \"noir_brillant\", \"noir_brillant\"]).T(M)",
  "p = revolution([(-.02, R_V), (.036, R_V - .006), (.055, 1.850), (.042, 1.750), (-.004, 1.715)], q(40), \"noir_brillant\", fins=[\"alu_brosse\", \"alu_brosse\", \"noir_brillant\", \"noir_brillant\"]).T(M)"),
 ("l = revolution([(-.004, 1.715), (-.055, 1.66), (-.135, 1.335)], q(32), \"eclairage\").T(M);", "l = revolution([(-.004, 1.715), (-.135, 1.335)], q(32), \"eclairage\").T(M);"),
 ("return p + revolution([(.18, .935), (.56, .770), (.735, .610), (1.02, .600), (1.068, .560), (1.045, .480), (.70, .440), (.70, 0)], q(22), \"noir_brillant\", fins=[\"noir_brillant\"] * 5 + [\"noir_mat\"] * 2).T(B), l",
  "return p + revolution([(.18, .935), (.56, .770), (.735, .610), (1.055, .592), (1.050, .485), (.70, .440), (.70, 0)], q(22), \"noir_brillant\", fins=[\"noir_brillant\"] * 4 + [\"noir_mat\"] * 2).T(B), l"),
 ("return revolution([(-.10, r), (.045, r), (.085, r - .035), (.095, r - .085), (.060, r - .135), (-.01, r - .150)], n, \"inox_poli\").T(M) + revolution([(.035, q), (.070, q - .012), (.080, q - .060), (.086, 0)], n - 8, \"plastique_blanc\").T(M)",
  "return revolution([(-.02, r), (.055, r - .004), (.095, r - .060), (.070, r - .130), (-.01, r - .150)], n, \"inox_poli\").T(M) + revolution([(.035, q), (.076, q - .030), (.086, 0)], n - 8, \"plastique_blanc\").T(M)"),
 ("revolution([(-.06, 1.16), (.095, 1.06), (.185, .97), (.215, .89), (.200, .82), (.145, .75), (.085, .60), (.060, .35), (.055, 0)], 32, SABLE)", "revolution([(-.06, 1.16), (.12, 1.04), (.210, .91), (.185, .80), (.085, .62), (.055, 0)], 28, SABLE)"),
 # porte-casques : une coque, sans faces cachees
 ('''    p = revolution([(-.03, R_C), (.25, R_C), (.315, 1.545), (.345, 1.47), (.350, 1.40)], 40, "plastique_noir").T(M); p += extrusion([tuple(q) for q in rond(0, 0, 1.40, 40)], .10, .350, [X.rect(1.02, 1.30, .14, .10, -.12, 30)], fin="plastique_noir").T(M) + X.bloc(X.rect(1.16, 1.44, .18, .10, -.12, 30), -.02, .10, .02, "noir_mat").T(M)''',
  '''    p = revolution([(-.02, R_C), (.27, R_C), (.330, 1.525), (.350, 1.42)], 40, "plastique_noir").T(M); C, t = rond(0, 0, 1.42, 40), T.direct(np.array(X.rect(1.02, 1.30, .14, .10, -.12, 30), float)); P, Tr, _, _ = T.triangule(C, [t], (9.0, 9.0)); m = len(t); i = np.arange(m); j = (i + 1) % m
    Tr = np.array([f if np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) > 0 else f[::-1] for f in Tr]); p += Piece().ajoute(np.c_[P, np.full(len(P), .350)], [tuple(f) for f in Tr], [[tuple(P[k]) for k in f] for f in Tr], "plastique_noir").T(M)          # dessus ajoure
    V = np.concatenate([np.c_[t, np.full(m, .350)], np.c_[t, np.full(m, .07)]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(t, -1, 0) - t, axis=1))]; p += Piece().ajoute(V, [(a, a + m, b + m, b) for a, b in zip(i, j)] + [tuple(range(m, 2 * m))], [[(s[a], 9.0), (s[a], 9.28), (s[a + 1], 9.28), (s[a + 1], 9.0)] for a in i] + [[(q[0] + 4, q[1]) for q in t]], "noir_mat").T(M)          # cuvette'''),
 # rubans ouverts
 ('"Joncs crème des joints autour de la porte et de l\'issue", "[M] N960MR, [P] Daher"))', '"Joncs crème des joints autour de la porte et de l\'issue", "[M] N960MR, [P] Daher", ouvert=1))'),
 ('"Surpiqûres ton sur ton le long des joints", "[E]"))', '"Surpiqûres ton sur ton le long des joints", "[E]", ouvert=1))'),
])
print("ok")
