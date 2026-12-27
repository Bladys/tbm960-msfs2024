"""compare_a.py <rendu sous la camera de A> <sortie> x0 y0 x1 y1 [zoom] : meme cadre dans la planche A et dans le rendu, cote a cote"""
import sys
from PIL import Image
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/references/A_chariot.png"; r, s = sys.argv[1:3]; b = [int(float(v)) for v in sys.argv[3:7]] if len(sys.argv) > 6 else [0, 0, 1520, 1600]; z = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
A = Image.open(R).convert("RGB"); B = Image.open(r).convert("RGB").resize(A.size, Image.LANCZOS); t = (int((b[2] - b[0]) * z), int((b[3] - b[1]) * z)); I = [q.crop(b).resize(t, Image.LANCZOS) for q in (A, B)]; S = Image.new("RGB", (2 * t[0] + 10, t[1]), (255, 0, 255)); S.paste(I[0], (0, 0)); S.paste(I[1], (t[0] + 10, 0)); S.save(s); print(S.size)
