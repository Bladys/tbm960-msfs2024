"""Raccords entre les lots reunis (nez3/reuni/src). Une seule fois."""
import io, ast
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/reuni/src/"
class F:
    def __init__(s,n): s.f=D+n; s.t=io.open(s.f,encoding="utf-8").read().replace("\r\n","\n"); s.k=0; s.n=n
    def r(s,a,b,k=1):
        c=s.t.count(a); assert c==k,(s.n,c,a[:110]); s.t=s.t.replace(a,b); s.k+=1; return s
    def w(s): ast.parse(s.t); io.open(s.f,"w",encoding="utf-8",newline="\n").write(s.t); print(s.n,s.k)
L='ARRONDI["composite_semelle"] = .03; GRAIN["composite_semelle"] = ("toile", .10, .0040); GRAIN["primaire_charniere"] = GRAIN["primaire_vert"]      # semelles tissees et charnieres des portes\n'
for n in ("cuisson.py","cuire_moteur.py"):
    f=F(n); f.r(L,L+'GRAIN["tresse_verte"] = GRAIN["gaine_verte"]; ARRONDI["fonte_reducteur"] = ARRONDI["fonte_grise"]; GRAIN["fonte_reducteur"] = GRAIN["fonte_grise"]; ARRONDI["nylon_beige"] = .025; GRAIN["nylon_beige"] = ("grain", .20, .0008)      # grosse tresse, reducteur, colliers de nylon\n'); f.w()
A=F("pieces_alentour.py")
A.r("V(12.5, 1.0, 31.8), V(10.7, 1.75, 29.6), V(9.0, 2.2, 28.6)], .5), .50, 18, f, lg=10.0)","V(12.7, .95, 31.2), V(11.75, 1.40, 28.8), V(10.5, 1.90, 27.0), V(9.0, 2.2, 26.2)], .5), .50, 18, f, lg=10.0)")      # devant l'injecteur du flanc gauche
A.r("T(repere(V(9.05, 2.2, 28.6), d)) + aux(ecrou(.15), [polaire(.86, 60 * i) for i in range(6)], .14).T(repere(V(9.05, 2.2, 28.6), d))","T(repere(V(9.05, 2.2, 26.2), d)) + aux(ecrou(.15), [polaire(.86, 60 * i) for i in range(6)], .14).T(repere(V(9.05, 2.2, 26.2), d))")
A.r('r = objet(tige(9.0, 13.6, 2.62, 40, f, 0).T(radial(44.5, 180)), "droite", **KW)','r = objet(tige(9.0, 13.6, 2.62, 40, f, 0).T(radial(K.E_VANNE, 180)), "droite", **KW)')
A.r("    M = radial(44.5, 180)\n","    M = radial(K.E_VANNE, 180)\n")
# la grosse tresse finit dans un joint gris derriere la gaine rouge [V] 865
A.r("V(17.95, 11.18, 64.95), V(16.75, 11.55, 65.25), V(15.6, 12.2, 65.5), V(15.0, 12.95, 66.1), V(14.92, 13.45, 66.9), V(15.0, 13.95, 68.2), V(15.25, 14.45, 70.9)]","V(17.95, 11.18, 64.75), V(16.75, 11.45, 65.0), V(15.6, 11.95, 65.3), V(15.15, 12.10, 65.45)]")
A.r("(17.15, 10.38, .60), (15.25, 14.45, .40), (7.33, 14.68, .46)","(17.15, 10.38, .60), (7.33, 14.68, .46)")
A.r("d = _pres(P, V(16.75, 11.55, 65.25)); h = h + manchon(P, d - .55, d + .45, R_TRESSE + .022, \"gaine_noire\", 14, .02)","d = longueur(P)[-1]; h = h + manchon(P, d - .95, d - .02, R_TRESSE + .05, \"gris_radiateur\", 14, .03) + manchon(P, d - 1.6, d - .95, R_TRESSE + .022, \"gaine_noire\", 14, .02)      # [V] 865 : elle finit dans un joint gris, derriere la gaine rouge du montant")
A.r("V(15.65, -4.6, 26.5), V(15.9, -2.6, 27.35)","V(15.65, -4.0, 27.05), V(15.9, -2.35, 27.55)")      # hors de la boite de l'ecope gauche
A.r('g = g + _embase(V(15.63, -4.85, 26.4), (0, 1, .35), .88, "alu_brut")','g = g + _embase(V(15.63, -4.25, 26.95), (0, 1, .35), .88, "alu_brut")'); A.w()
C=F("pieces_capot.py"); C.r("np.array([-c * .38, -1.20, 0])","np.array([c * .12, -1.20, 0])"); C.r("np.array([-c * .38, 0, 0])","np.array([c * .12, 0, 0])"); C.w()
M=F("pieces_moteur.py")
M.r("quatre balais sur les deux pistes de cuivre de la bague collectrice","six balais sur les trois pistes de cuivre de la bague collectrice")
M.r("        for y in (7.0, 7.46):\n            p = p + boite((x - .19, x + .19), (y - .11, y + .11), (.25, .405), \"cuivre\", .02).T(X)","        for y in (6.93, 7.24, 7.55):\n            p = p + boite((x - .19, x + .19), (y - .09, y + .09), (.25, .385), \"cuivre\", .02).T(X)"); M.w()
