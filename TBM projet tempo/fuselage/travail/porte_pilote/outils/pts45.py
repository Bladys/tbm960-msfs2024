import io, contextlib, sys, math
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan
from PIL import Image, ImageDraw
V = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/vues/"
o = Image.new("RGB", (1926, 1560))
for k, f in enumerate(("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/portes/n330kt_ml_pil.jpg", V + "v330.png")):
    I = Image.open(f).convert("RGB"); print(I.size); I = I.resize((960, 1560)); D = ImageDraw.Draw(I); S = np.arange(80, 128, .25); q, w, _ = au(S); P = p330(np.concatenate([K.point(q[i:i + 1] - .36 * w[i:i + 1], float(Q.d_tube(S[i]))) for i in range(len(S))])); D.line([tuple(p) for p in P], fill="red", width=2)
    P = p330(K.point(q, -.05)); D.line([tuple(p) for p in P], fill="lime", width=1); o.paste(I, (k * 966, 0))
o.save(V + "zz1.jpg", quality=88)
