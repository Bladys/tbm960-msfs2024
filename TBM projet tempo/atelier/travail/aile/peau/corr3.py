F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py"; s = open(F, encoding="utf-8").read(); n0 = len(s)
def rem(a, b, k=1):
    global s
    assert s.count(a) == k, (s.count(a), a[:90]); s = s.replace(a, b)
# coins avant du bout d'aile : le contour passe par les deux coins de la limite commune
rem('bout = np.concatenate([[q], L[i:k]])[::-1]', 'bout = np.concatenate([[q], L[i:k + 1]])[::-1]')
rem('bout = np.concatenate([L[k:i + 1], [q]])', 'bout = np.concatenate([L[k - 1:i + 1], [q]])')
# decoupes : bord avant 6 mm plus loin, sous le carenage ; rail E : la cote commune (le corps du verin y passe)
rem('float(G.RAIL_I.pt(G.DECOUPE_RAIL_I["s"], 400)[2]), float(G.RAIL_E.pt(G.DECOUPE_RAIL_E["s"], 230)[2])', 'float(G.RAIL_I.pt(G.DECOUPE_RAIL_I["s"] - 6, 400)[2]), float(G.RAIL_E.pt(G.DECOUPE_RAIL_E["s"] - 6, 230)[2])')
rem('bord_carenage("E", A_CE, plan_a(COUPE_E, G.LEVRE_B), COUPE_E[1])', 'bord_plan_t(COUPE_E, A_CE, plan_a(COUPE_E, G.LEVRE_B), pas=2.0)')
# nez du volet plus plein pres du rail interieur
rem('def d_plat(x, g):', '''def releve(x): return .40 * np.clip((42.5 - np.asarray(x, float)) / 5.5, 0, 1)      # le nez du volet (module volet, bosse sur le chariot interieur) depasse la courbe commune de .39 in a x 35, 0 a x 42 : le chapeau s'efface d'autant
FERRURES_SP = (159.4, 186.4)                             # ferrure et appui du spoiler (module gauchissement) : le panneau descend de .60 dessous, devant le nez du volet
def poche(x, g): x, g = np.asarray(x, float), np.asarray(g, float); return .60 * np.clip((g - .90) / .20, 0, 1) * sum(np.clip((1.95 - np.abs(x - c)) / .6, 0, 1) for c in FERRURES_SP)
def d_plat(x, g):''')
rem('c0, c1 = d_plat(x, e(G_PLI)), d_base(x), d_volet(x, e(G_C0)) - .015, d_volet(x, e(G_C1)) - .015', 'c0, c1 = d_plat(x, e(G_PLI)), d_base(x), d_volet(x, e(G_C0)) - .015 - releve(x), d_volet(x, e(G_C1)) - .015 - releve(x)')
rem('d_volet(x, g) - .015, rampe(G_C1, G_B, c1, b)', 'd_volet(x, g) - .015 - releve(x), rampe(G_C1, G_B, c1, b)')
rem('return sans + A * (avec - sans)', 'return sans + A * (avec - sans) + poche(x, g)')
rem('    X = np.array(X + [(195.1, 1), (195.95, 0)]); Z = [X[0]]', '    X = np.array(sorted(X + [(x + d, 1) for x in FERRURES_SP for d in (-1.95, -1.35, 1.35, 1.95)] + [(195.1, 1), (195.95, 0)])); Z = [X[0]]')
# fond du logement du spoiler prolonge jusqu'a la joue ; doublure de la baie E raccordee au panneau
rem('q = np.concatenate([K[i:, 8:], C[i:, -1:]], 1); R.append', 'q = np.concatenate([K[i:, 8:], C[i:, -1:]], 1); z = q[-1].copy(); z[:, 0] = 196.52; z[:, 1] += y_haut(z[:, 0], z[:, 2]) - y_haut(q[-1, :, 0], z[:, 2]); q = np.concatenate([q, z[None]]); R.append')
rem('np.r_[T_E - .04, float(t_de(G.RAIL_E.pt(0, 0, 26.8)))])', 'np.r_[T_E - .04, T_E + .42, float(t_de(G.RAIL_E.pt(0, 0, 26.8)))])')
rem('P, D = coupe_logement(t, [0, 0]); P[:, 5:, 1] = y_haut(P[:, 5:, 0].ravel(), P[:, 5:, 2].ravel()).reshape(2, -1) - .13', 'P, D = coupe_logement(t, np.zeros(len(t))); P[k:, 5:, 1] = y_haut(P[k:, 5:, 0].ravel(), P[k:, 5:, 2].ravel()).reshape(len(t) - k, -1) - .13')
# nervures
rem('def courbe_plan(plan, g0, recul, n=13):', 'def courbe_plan(plan, g0, recul, n=13, sup=0.0):')
rem('ecartes du volet de recul"""', 'ecartes du volet de recul ; sup : ecart de plus au nez (volet plus plein que la courbe commune)"""')
rem('q = q if q[-1, 0] > 0 else -q; L = L + recul * q; return', 'q = q if q[-1, 0] > 0 else -q; L = L + (recul + sup * np.clip(((L[:, 0] - a0) / (a1 - a0) - .36) / .30, 0, 1))[:, None] * q; return')
rem('C = plan_rail(*plan, vers); K = courbe_plan(plan, .36, .06); ah = float(G.LONGERON_AR(K[0, 0])) - .01; H = section_plan(plan, lin(ah, K[0, 2] + .05, 7), "h", -.10);', '''C = plan_rail(*plan, vers); K = courbe_plan(plan, .36, .06, sup=0.0 if vers else .40); ah = float(G.LONGERON_AR(K[0, 0])) - .01; H = section_plan(plan, lin(ah, K[0, 2] + .05, 7), "h", -.10)
        if vers: Z = coupe_logement([T_E - .04], [0])[0][0, ::-1] - [0, .004, 0]; H = np.concatenate([section_plan(plan, [ah, float(Z[0, 2]) + .02], "h", -.10), Z[Z[:, 2] > K[0, 2] + .05]])      # sous le bout du spoiler : la nervure s'arrete au panneau
        ''')
rem('courbe_plan(LOG_I, .5, .16, 9)', 'courbe_plan(LOG_I, .5, .16, 9, sup=.40)')
# raidisseurs du longeron : loin des poulies du module gauchissement
rem('124.8, 136.8, 160.5, 184.0, 208.0', '124.8, 136.8, 164.6, 180.6, 208.0')
# talon : disparait si les cotes communes ferment l'espace
rem('    from mathutils.geometry import tessellate_polygon; from mathutils import Vector\n', '    if FIXE_I[1] < -52: return []      # le volet va jusqu\'au karman (constat du module volet sur DGA 1372) : plus de talon\n    from mathutils.geometry import tessellate_polygon; from mathutils import Vector\n')
open(F, "w", encoding="utf-8", newline="\n").write(s); print("ecrit", n0, "->", len(s))
