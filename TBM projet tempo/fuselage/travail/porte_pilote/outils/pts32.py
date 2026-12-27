import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan; import commun as CO
from PIL import Image, ImageDraw
# photo n330 : zone du pene avant, abscisses portees sur le chant de la garniture a d -2
I = Image.open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/portes/n330kt_ml_pil.jpg").convert("RGB")
def pt(s, d): M = Q.sur_porte(f_haut, s, d); return p330(M[:3, 3][None])[0]
S = np.arange(84, 98.1, .5); P = {}
for s in S:
    try: P[s] = (pt(s, -1.4), pt(s, -2.0), pt(s, -2.8))
    except SystemExit: pass
al = np.array([v for p in P.values() for v in p]); lo, hi = al.min(0) - 40, al.max(0) + 40; k = 3.0; J = I.crop(tuple(int(v) for v in (*lo, *hi))).resize((int((hi[0] - lo[0]) * k), int((hi[1] - lo[1]) * k)), 3).point(lambda v: int(255 * (v / 255) ** .8)); D = ImageDraw.Draw(J)
for s, (a, b, c) in P.items():
    D.line([tuple((a - lo) * k), tuple((c - lo) * k)], fill="red" if s == int(s) else "yellow"); D.text(tuple((c - lo) * k), "%g" % s, fill="red") if s == int(s) else None
D.line([tuple((v[1] - lo) * k) for v in P.values()], fill="lime"); J.save(V_ if False else "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/vues/zz1.jpg", quality=92); print(J.size, lo)
