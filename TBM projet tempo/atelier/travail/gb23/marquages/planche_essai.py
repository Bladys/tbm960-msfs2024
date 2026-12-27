# planche de controle des dessins sur fond de la couleur de leur support (essai, hors livraison)
import sys, os
from PIL import Image
sys.path.insert(0, sys.argv[1]); from pieces_gb23_marquages import TAILLES
D = os.path.join(sys.argv[1], "decors"); noms = [n for n in TAILLES if len(sys.argv) < 4 or any(m in n for m in sys.argv[3].split(","))]; L = float(sys.argv[4]) if len(sys.argv) > 4 else 6.0
FOND = dict(logo=(215, 172, 8), triangle=(215, 172, 8), levage=(215, 172, 8), lanceur=(26, 27, 30)); X = Y = 12; H = 0; W = 1900; P = Image.new("RGB", (W, 3000), (90, 90, 92))
for n in noms:
    l, h, p = TAILLES[n]; i = Image.open(os.path.join(D, n + ".png")).convert("RGBA").resize((round(l * L), round(h * L)), Image.LANCZOS); f = Image.new("RGBA", (i.width + 16, i.height + 16), FOND.get(n[9:], (120, 122, 126)) + (255,)); f.alpha_composite(i, (8, 8))
    if X + f.width > W: X, Y, H = 12, Y + H + 12, 0
    P.paste(f.convert("RGB"), (X, Y)); X += f.width + 12; H = max(H, f.height)
P.crop((0, 0, W, Y + H + 12)).save(sys.argv[2])
