"""controles chiffres du mouvement a 0 ; 0,1 ; 0,294 ; 0,6 ; 1 (hors de Blender)"""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile")
import math, numpy as np, cotes_aile as G, mouv_aile_mecavolet as V
import famille as FA
E = (0, .1, .294, .6, 1)
def M(e):
    et = G.etat(volet=e) if not isinstance(G.etat, dict) else dict(G.etat, volet=e)
    P = G.brut(et) if callable(getattr(G, "brut", None)) else None
    return et, P
print("etat", G.etat if isinstance(G.etat, dict) else "fonction")
T = lambda m, p: (m @ np.array([*p, 1.0]))[:3]
for e in E:
    d = G.VOLET_MAX * e; Mv = G.tourne_volet(d) if callable(G.tourne_volet) else None; L = []
    for k, c in V.C3.items():
        r = G.RAILS[k[0]]; q = r.sht(T(Mv, c)); R = math.hypot(q[0], q[1]); a = math.degrees(math.atan2(q[0], q[1])); g0, g1 = V.GLISSE[k[0]]; R0 = V.R3[k]
        L.append("%s R %.3f (nominal %.0f, jeu haut %.2f bas %.2f) angle %.2f bouts %.1f/%.1f mm t %.2f" % (k, R, R0, R0 + 12 - R - V.RG, R - V.RG - (R0 - 12), a, (a - g0) * V.RAD * R0 + .2, (g1 - a) * V.RAD * R0 + .2, q[2]))
    print("volet %.3f = %.1f deg" % (e, d)); print("   " + "\n   ".join(L))
    for k in "IE":
        r = G.RAILS[k]; p = np.array(G.pivot(r)); n = np.array(G.ecrou(r, d)); l = np.linalg.norm(n - p) * 25.4; D = V.VERIN[k]; a, b = l + D["nut"][0], l + D["nut"][1]; f0, f1 = D["fil"]; u0 = np.array(G.ecrou(r, 0.0)) - p; u1 = n - p; ang = math.degrees(math.acos(np.clip(u0 @ u1 / np.linalg.norm(u0) / np.linalg.norm(u1), -1, 1)))
        s = r.sht(n); print("   verin %s : pivot-ecrou %.1f mm, filet pris dans l'ecrou %.1f sur %.1f mm, ecrou-bout du tube %.1f mm, ecrou-butee %.1f mm, corps pivote de %.2f deg, tours %.2f, ecrou R %.2f t %.2f" % (k, l, min(b, f1) - max(a, f0), b - a, a - D["bout_tube"], D["bout"][0] - b, ang, G.tours(d), math.hypot(s[0], s[1]), s[2]))
    for k in "ICE":
        kq = V_ = {"I": 267, "C": 211, "E": 151}[k]; x = kq * math.sin(math.radians(d)) + 10; print("   ecart des carenages %s a la quille : %.0f mm" % (k, x), end="")
    print()
print("bielles et paliers")
for j in range(3):
    x = G.FERRURES_LOGEMENT[j]; P = np.array(G.ligne_bielles(x)); r = []
    for i in (j + 1, j + 2):
        a, b = map(np.array, G.BIELLES[i]); u = (b - a) / np.linalg.norm(b - a); r.append(round(float(np.linalg.norm(np.cross(P - a, u))) * 25.4, 3))
    print("palier", j + 1, "x %.1f" % x, "distance de l'axe des deux bielles voisines (mm)", r, "PALIERS", np.round(np.array(G.PALIERS[j]) - P, 3).tolist() if len(np.shape(G.PALIERS)) > 1 else G.PALIERS)
