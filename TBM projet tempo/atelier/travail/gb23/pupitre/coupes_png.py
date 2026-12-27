import sys, json
from PIL import Image, ImageDraw, ImageFont
L = json.load(open(sys.argv[1])); S = 9.0; F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 17)
C = {"PUP_": (20, 90, 200), "CHA_": (200, 60, 20), "CAR_": (20, 140, 60), "MOT_": (120, 120, 120), "CAB_": (150, 30, 160)}
def vue(a0, a1, h0, h1):
    I = Image.new("RGB", (int((a1 - a0) * S), int((h1 - h0) * S)), (255, 255, 255)); D = ImageDraw.Draw(I); noms = {}
    for a in range(int(a0) // 10 * 10, int(a1) + 1, 10): D.line([((a - a0) * S, 0), ((a - a0) * S, I.size[1])], fill=(228, 228, 228)); D.text(((a - a0) * S + 2, I.size[1] - 20), str(a), fill=(120, 120, 120), font=F)
    for h in range(int(h0) // 10 * 10, int(h1) + 1, 10): D.line([(0, (h1 - h) * S), (I.size[0], (h1 - h) * S)], fill=(228, 228, 228)); D.text((2, (h1 - h) * S - 19), str(h), fill=(120, 120, 120), font=F)
    for n, a, h, b, k in L:
        if max(a, b) < a0 or min(a, b) > a1 or max(h, k) < h0 or min(h, k) > h1: continue
        D.line([((a - a0) * S, (h1 - h) * S), ((b - a0) * S, (h1 - k) * S)], fill=C.get(n[:4], (0, 0, 0)), width=2); noms.setdefault(n, ((a + b) / 2, (h + k) / 2))
    for i, (n, (a, h)) in enumerate(sorted(noms.items())): D.text((8, 6 + 19 * i), n, fill=C.get(n[:4], (0, 0, 0)), font=F)
    return I
P = [vue(40, 115, 545, 640), vue(-300, -225, 545, 640)]; I = Image.new("RGB", (P[0].size[0] + P[1].size[0] + 12, P[0].size[1]), (0, 0, 0)); I.paste(P[0], (0, 0)); I.paste(P[1], (P[0].size[0] + 12, 0)); I.save(sys.argv[2])
