import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile")
import cotes_aile as G, numpy as np
np.set_printoptions(suppress=True, precision=2, linewidth=220)
def hpeau(r, s, t, face):
    h = 400.0
    for _ in range(12):
        p = r.pt(s, h, t); y = float((G.y_haut if face == "h" else G.y_bas)(p[0], p[2])); h += (y - p[1]) / G.H_VOLET[1] * 25.4
    return h
if __name__ == "__main__":
    print("U", G.U_VOLET, "R", G.R_VOLET, "H", G.H_VOLET, "Z de mat", G.RAIL_I.mat()[:3, 2], "t=+25.4 ->", G.RAIL_I.pt(0, 0, 25.4) - G.RAIL_I.O)
    for k, r in G.RAILS.items():
        a = [float(G.LONGERON_AR(r.pt(-300, 400, t)[0])) for t in (0,)][0]
        s_l = [float(r.sht(G.P3(r.pt(0, h, 0)[0], r.pt(0, h, 0)[1], a))[0]) for h in (250, 400, 550)]
        print("rail", k, "longeron ar en s", np.round(s_l, 1), "bord peau intrados fixe s", round(float(r.sht(G.P3(r.pt(0, 350, 0)[0], r.pt(0, 350, 0)[1], float(G.LEVRE_B(r.pt(0, 350, 0)[0]))))[0]), 1), "nez volet", round(float(r.sht(G.P3(r.pt(0, 350, 0)[0], r.pt(0, 350, 0)[1], float(G.a_nez(r.pt(0, 350, 0)[0]))))[0]), 1), "levre haut", round(float(r.sht(G.P3(r.pt(0, 450, 0)[0], r.pt(0, 450, 0)[1], float(G.LEVRE(r.pt(0, 450, 0)[0]))))[0]), 1))
        S = np.arange(-400, 401, 50)
        for t in (-30, 0, 30): print("  t", t, "haut", [round(hpeau(r, s, t, "h")) for s in S]); print("       bas ", [round(hpeau(r, s, t, "b")) for s in S])
    print(list(S))
    for k, r in (("I", G.RAIL_I), ("E", G.RAIL_E)):
        for d in (0, 3.4, 10, 20.4, 34):
            q = r.sht(G.ecrou(r, d)); p = r.sht(G.pivot(r)); L = np.linalg.norm(q - p); print(k, d, "ecrou", q, "angle vis", round(np.degrees(np.arctan2(q[1] - p[1], q[0] - p[0])), 2), "L", round(L, 1), "tours", round(G.tours(d), 2))
    print("sortie", G.RAIL_I.sht(G.SORTIE_FUSELAGE), G.SORTIE_FUSELAGE); print("bielles", G.BIELLES)
