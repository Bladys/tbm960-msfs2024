# decoupe la meme zone dans les trois volets d'une planche c_<vue>.jpg, avant et apres : photo | avant | apres
import sys
from PIL import Image, ImageEnhance
v, x0, y0, x1, y1, L, s = sys.argv[1], *[float(t) for t in sys.argv[2:6]], int(sys.argv[6]), sys.argv[7]
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/empennage/"
a, b = (Image.open(D + d + "/c_%s.jpg" % v).convert("RGB") for d in ("vues_avant", "vues")); w = (b.width - 16) // 3; w = 1200; o = b.width - 1200
B = (int(x0), int(y0), int(x1), int(y1)); P = [b.crop(B), a.crop((B[0] + o, B[1], B[2] + o, B[3])), b.crop((B[0] + o, B[1], B[2] + o, B[3]))]
H = int(L * (B[3] - B[1]) / (B[2] - B[0])); P = [p.resize((L, H), Image.LANCZOS) for p in P]
if len(sys.argv) > 8: P[0] = P[0].point(lambda t: int(255 * (t / 255) ** (1 / float(sys.argv[8]))))
O = Image.new("RGB", (3 * L + 12, H), (255, 0, 255))
for i, p in enumerate(P): O.paste(p, (i * (L + 6), 0))
O.save(s, quality=92)
