from plans import *
R = {1: [(225, 632), (310, 650), (395, 668), (478, 688), (565, 706), (655, 722), (745, 742), (832, 762), (925, 778), (1015, 790)], 2: [(210, 765), (293, 780), (378, 797), (463, 818), (553, 833), (643, 852), (732, 870), (820, 893), (910, 913), (1000, 932)], 3: [(200, 890), (272, 905), (355, 925), (440, 945), (530, 967), (620, 985), (708, 1005), (985, 1070)],
  4: [(255, 1037), (340, 1055), (425, 1078), (515, 1095), (605, 1117), (697, 1140), (785, 1160), (878, 1185), (975, 1207)], 5: [(243, 1167), (330, 1185), (415, 1210), (503, 1232), (592, 1255), (685, 1273), (778, 1298), (868, 1318), (958, 1340)], 6: [(230, 1297), (315, 1320), (400, 1338), (487, 1360), (578, 1385), (668, 1408), (760, 1433), (850, 1457), (940, 1482)],
  7: [(215, 1430), (300, 1450), (383, 1472), (470, 1497), (560, 1517), (655, 1530), (743, 1570), (833, 1592)], 8: [(270, 1585), (358, 1607), (443, 1632), (628, 1683), (718, 1708), (805, 1733)]}
c = CAMS["E"]; O = H(c[:3])[0]
def surplan(crop, uv, p0, n):
    im, q = lu(crop, *uv); k = CAMS[im]; o = H(k[:3])[0]; d = H(k[:3] + rayon(k, [q])[0])[0] - o; return o + ((np.array(p0) - o) @ n) / (d @ n) * d
p1, p2 = np.array([-22.55, -2.13, -119.]), np.array([-21.72, -10.45, -119.]); u = np.array([0, 0, -1.]); v = (p2 - p1) / np.linalg.norm(p2 - p1); n = np.cross(v, u); n = n if n[0] > 0 else -n; print("normale plaque", n.round(3), "inclinaison sur la verticale %.1f deg" % np.degrees(np.arcsin(abs(v[0]))))
def st(crop, uv, h=.35): q = surplan(crop, uv, p1 + h * n, n); return (q - p1) @ u + 0., (q - p1) @ v, q
if __name__ == "__main__":
    for k, L in R.items():
        A = np.array([st("c2", uv)[:2] for uv in L]); print("rang", k, "t moyen %.2f (pente %.3f)" % (A[:, 1].mean(), np.polyfit(A[:, 0], A[:, 1], 1)[0]), "a :", (-119 - A[:, 0]).round(2).tolist(), "pas", np.diff(A[:, 0]).round(2).tolist())
    print("cadre haut ar", [x.round(2) if hasattr(x, "round") else x for x in st("c2", (1095, 705), 0)], "bas 590", [np.round(x, 2) for x in st("c2", (590, 1738), 0)])
    # bande superieure
    q1, q2 = np.array([-22.70, -1.68, -119.]), np.array([-23.46, -.64, -119.]); w2 = (q2 - q1) / np.linalg.norm(q2 - q1); m = np.cross(w2, u); m = m if m[0] > 0 else -m; print("bande : normale", m.round(3), "inclinaison sur la verticale %.1f deg, hauteur %.2f" % (np.degrees(np.arcsin(abs(w2[0]))), np.linalg.norm(q2 - q1)))
    for nom, uv, h in (("ESS BUS TIE garde", (230, 325), .6), ("AP SERVOS", (400, 415), .35), ("FLAPS", (518, 435), .35), ("AIL TRIM", (640, 460), .35), ("RUD TRIM", (765, 485), .35), ("LDG GEAR", (895, 497), .35)):
        q = surplan("c2", uv, q1 + h * m, m); print("  %-18s x %.2f y %.2f a %.2f ; le long de la bande %.2f" % (nom, *q, (q - q1) @ w2))
    # extincteur : axe approche par les bords du corps, vus dans E et D
    for nom, uv in (("E manometre", (4700 + (253 - 28) / .7, 2500 + (455 - 28) / .7)),): print(nom, np.round(uv, 0))
