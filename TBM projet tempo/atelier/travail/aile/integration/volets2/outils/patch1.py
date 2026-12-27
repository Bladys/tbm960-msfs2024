import os, sys, re
FD, U = sys.argv[1], sys.argv[2]
def lire(n): return open(os.path.join(FD, n), encoding="utf8").read()
def ecrire(n, s): t = os.path.join(FD, n + ".tmp_v2"); open(t, "w", encoding="utf8", newline="\n").write(s); os.replace(t, os.path.join(FD, n))
# 1. geometrie des coques dans mouv_aile_mecavolet.py
m = lire("mouv_aile_mecavolet.py"); c = open(os.path.join(U, "outils/carene.py"), encoding="utf8").read(); rep = "# ================================================================== groupes et mouvement\n"; assert m.count(rep) == 1 and "def coque(" not in m
m = m.replace(rep, c.rstrip("\n") + "\n\n\n" + rep); ecrire("mouv_aile_mecavolet.py", m)
# 2. pieces_aile_mecavolet.py
p = lire("pieces_aile_mecavolet.py")
def coupe(a, b, neuf):
    global p
    assert p.count(a) == 1 and p.count(b) >= 1, (p.count(a), p.count(b), a[:60]); i = p.index(a); j = p.index(b, i); p = p[:i] + neuf + p[j:]
coupe("def _plans(k):\n", "TROU_CABLE = ", "")
coupe("QUILLES = dict(", "def carenage(k, moitie, ep=2.5):", "")
coupe("def carenage(k, moitie, ep=2.5):", "def _levre_joint(C, N, fin):", open(os.path.join(U, "outils/carenage_neuf.py"), encoding="utf8").read())
def rem(a, b, n=1):
    global p
    assert p.count(a) == n, (p.count(a), a[:90]); p = p.replace(a, b)
rem("from mouv_aile_mecavolet import coins, rond, sh, arc\n", "from mouv_aile_mecavolet import coins, rond, sh, arc, h_peau, coque, stations, s_bf, FLANC_E, JOINT\n")
rem("# ================================================================== carenages : coques de 2,5 mm ; quille et flancs des cotes communes, section relevee sur les vraies pieces\n", "# ================================================================== carenages : coques de 2,4 mm a bout plein ; leur face exterieure est decrite dans mouv_aile_mecavolet.py (coque)\n")
# vis : cuvette
rem('lev = 0.0      # la coque est bombee : la coupelle (cone de r 8,2 z 0,10 a r 4,4 z 0,95) monte juste assez pour ne pas y rentrer', 'lev = 0.0      # la coque est bombee : la cuvette monte juste assez pour ne pas y rentrer')
rem("lev = max(lev, 8 - h[3] / K - (.10 + (8.2 - q) * .85 / 3.8) + .06)", "lev = max(lev, 8 - h[3] / K - float(np.interp(-q, [-r for _, r in CUVETTE], [z for z, _ in CUVETTE])) + .06)")
rem("for q in (4.4, 5.6, 6.8, 8.0):", "for q in (5.0, 6.1, 7.2, 8.4):")
rem('q = q + croix(4.4, .95, 1.3, "vis_peinte", 25 * i, 10, .8).T(loc("E"', 'q = q + croix(4.4, .95, 1.3, "vis_peinte", 25 * i, 10, .8, "vis_peinte").T(loc("E"')
ecrire("pieces_aile_mecavolet.py", p); print("ok", len(p))
