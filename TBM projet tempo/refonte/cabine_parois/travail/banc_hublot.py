# banc d'essai des fonctions de hublot, hors de Blender : contours, normales, triangles, pose sur les photos calees
import sys, os, re, math
SF, SRC, OUT = sys.argv[1:4]; sys.path[:0] = [SF, os.path.dirname(os.path.abspath(__file__))]; sys.argv = [sys.argv[0], SF, OUT, "02"] 
import numpy as np, tolerie as T, cotes_fuselage as F, surface_fuselage as S
V = open(os.path.join(SF, "pieces_fus_vitrage.py"), encoding="utf8").read()
def fonction(n): m = re.search(r"^def %s\(.*?(?=^(?:def |class |# =====|[A-Z_]+ ?[,=]))" % n, V, re.S | re.M); return m.group(0)
G = dict(np=np, math=math, T=T, F=F, S=S, CREME="garniture_claire", GRIS="garniture_grise", DECORS=[])
for n in ("leger", "courbe", "nappe_boucle"): exec(fonction(n), G)
for f in ("bloc_hublot.py", "bloc_cadre.py"): exec(open(os.path.join(SRC, f), encoding="utf8").read(), G)
if __name__ == "__main__":
    from superpose import PHO, P0, proj, Image, ImageDraw
    tot = 0
    for h in ("F1", "F2", "F3", "R1", "R2", "R3", "R4"):
        k, C, R, v = G["_bords"](h); blocs = G["cadre_hublot"](h); nt = [sum(len(f) - 2 for f in b[1]) for b in blocs]; tot += sum(nt); mauvais = []
        for ib, (Ve, Fa, N, U, M) in enumerate(blocs):                             # normale des coins contre normale de la face
            c = 0
            for f in Fa:
                q = Ve[list(f)]; g = sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(f) - 1)); g /= max(np.linalg.norm(g), 1e-12); m = N[c:c + len(f)]; m = m / np.linalg.norm(m, axis=1, keepdims=True); c += len(f)
                if (m @ g).min() < .30: mauvais.append((ib, round(float((m @ g).min()), 2)))
        print(h, "points", len(C), "triangles", nt, sum(nt), "normales loin des faces", len(mauvais), mauvais[:6]); 
    print("total", tot)
    for ph in ("02", "07", "04", "05"):
        n, cam, w = PHO[ph]; im = Image.open(P0 + "images/" + n).convert("RGB"); e = max(1, 2400 / im.width); im = im.resize((int(im.width * e), int(im.height * e)), Image.LANCZOS); d = ImageDraw.Draw(im); k0 = im.width / w
        def trace(P, coul, ep=2, ferme=True):
            uv, z = proj(cam, P); uv = uv * k0; q = [tuple(x) for x in uv]; q = q + q[:1] if ferme else q; zz = np.r_[z, z[:1]]
            for i in range(len(q) - 1):
                if zz[i] > 3 and zz[i + 1] > 3 and all(-3000 < x < 9000 for x in q[i] + q[i + 1]): d.line([q[i], q[i + 1]], fill=coul, width=ep)
        for h in ("F1", "F2", "F3", "R1", "R2", "R3", "R4"):
            k, C, R, v = G["_bords"](h); trace(k.point(C, G["D_TEINTE"]), (255, 0, 60)); trace(k.point(R, -2.6), (0, 170, 255)); _, Q, b, s = G["pave"](h); trace(k.point(Q, G["D_PAVE"]), (0, 255, 0)); trace(k.point(np.array([[b[0] - s * .075, b[1] - 1.9], [b[0] - s * .075, b[1] + 1.9]]), G["D_PAVE"] - .296), (255, 255, 0), 2, False)
        im.save(os.path.join(OUT, "b%s.jpg" % ph), quality=93)
