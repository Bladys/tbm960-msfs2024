F='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_jambe.py'
s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
# reperes du verin : une direction de reference qui ne soit jamais parallele a l'axe (quatre vis et trois raccords etaient ecrases)
r("def xv(x, y, z, d, h=UX): return MV_ @ repere((x, y, z), d, h)","def xv(x, y, z, d, h=None): return MV_ @ repere((x, y, z), d, h if h is not None else (UZ if abs(norme(np.array(d, float))[0]) > .9 else UX))")
# raccord leger
r("def coq(profil, n, fin, **k):","""def raccord(r, fin="inox"):
    \"\"\"ecrou de raccord hydraulique et sa manchette, axe z, entree en z = 0\"\"\"
    return six_pans(3.3 * r, 1.75 * r, fin=fin) + revolution([(1.6 * r, r * 1.3), (3.05 * r, r * 1.3), (3.2 * r, r * 1.0)], 10, fin)


def coq(profil, n, fin, **k):""")
# tourillons, ecrou de tete
r('''q = q + revolution([(0, .30), (0, .72), (.07, .72), (.07, .30)], 24, "inox", ferme=True).T(M3) + creneaux(1.02, .42, .32, "cadmium_jaune").T(M3 @ tra(0, 0, .05))''','''q = q + revolution([(0, 0), (0, .72), (.06, .72), (.06, 0)], 24, "inox").T(M3) + creneaux(1.02, .42, .32, "cadmium_jaune").T(M3 @ tra(0, 0, .05))''')
r('revolution([(-.05, 0), (-.05, .31), (.50, .31), (.54, .27), (.54, .14), (.36, .14), (.36, 0)], 16, "acier_usine").T(M3)','revolution([(.05, 0), (.05, .31), (.52, .31), (.54, .28), (.54, 0)], 12, "acier_usine").T(M3)')
# verin
r("for t in np.linspace(0, 2 * math.pi, 6, endpoint=False)], 40, \"inox\", ferme=True)","for t in np.linspace(0, 2 * math.pi, 4, endpoint=False)], 40, \"inox\", ferme=True)")
r("six_pans(2.30, .46, trou=.70, fin=\"alu_brosse\", deux_faces=True, n_trou=24)","six_pans(2.30, .46, trou=.60, fin=\"alu_brosse\", deux_faces=True, n_trou=12)")
r("(1.36, 1.05), (1.36, 1.10), (1.40, 1.14), (4.44, 1.14), (4.46, 1.12), (4.50, 1.12), (4.52, 1.135), (5.50, 1.135), (5.53, 1.10)]","(1.36, 1.05), (1.36, 1.10), (1.40, 1.14), (5.50, 1.14), (5.53, 1.10)]")
# bagues des pieds, rivets, valves, graisseur
r("[(1.88, .41), (1.88, .565), (1.95, .58), (1.995, .58), (2.005, .565), (2.005, .41)], 28","[(1.88, .41), (1.88, .565), (1.99, .58), (2.005, .565), (2.005, .41)], 28")
r("revolution([(.02, 0), (.02, .05), (.055, .042), (.065, .02), (.065, 0)], 8, \"alu_brosse\", seuil=60)","revolution([(.02, .0), (.02, .05), (.055, .038), (.062, 0)], 7, \"alu_brosse\", seuil=60)")
r("revolution([(.33, 0), (.33, .25), (.36, .27), (.50, .27), (.53, .24), (.53, 0)], 18, fin)","revolution([(.33, 0), (.33, .265), (.51, .265), (.53, .24), (.53, 0)], 18, fin)")
r("revolution([(.78, 0), (.78, .15), (.81, .165), (1.06, .165), (1.12, .13), (1.14, 0)], 14, \"jaune_vif\", seuil=40)","revolution([(.78, 0), (.78, .165), (1.06, .165), (1.12, .13), (1.14, 0)], 12, \"jaune_vif\", seuil=40)")
r("revolution([(-.06, 0), (-.06, .19), (.012, .19), (.025, .175), (.025, .13), (.005, .12), (.005, .07), (.045, .055), (.06, .03), (.06, 0)], 18, \"inox\")","revolution([(-.06, 0), (-.06, .19), (.015, .19), (.025, .13), (.005, .12), (.005, .07), (.045, .055), (.06, 0)], 16, \"inox\")")
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
