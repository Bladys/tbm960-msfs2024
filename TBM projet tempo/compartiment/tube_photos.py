from droit_tube import *
from PIL import Image, ImageDraw
A = anneaux(PC.AXE_ECH)
def vue(ph, c, sortie, marge=60, z=2.0):
    B = A * [c, 1, 1]; p = proj(ph, B.reshape(-1, 3)).reshape(B.shape[:2] + (2,)); x0, y0 = p.min((0, 1)) - marge; x1, y1 = p.max((0, 1)) + marge
    im = Image.open(os.path.join(ICI, "../fuselage/pointage/photos/%s.jpg" % ph)).convert("RGB").crop((int(x0), int(y0), int(x1), int(y1))); im = im.resize((int(im.width * z), int(im.height * z)), Image.LANCZOS); im = im.point(lambda v: min(255, int(255 * (v / 255) ** .75))); d = ImageDraw.Draw(im)
    for r in p[::3]: d.line([tuple((q - [int(x0), int(y0)]) * z) for q in np.vstack([r, r[:1]])], fill="#00ff40")
    t = np.linspace(0, 2 * np.pi, 80); rim = np.array([PC.pt(PC.DEC_S + PC.DEC_R * np.cos(a), PC.abscisse(PC.DEC_S + PC.DEC_R * np.cos(a), y=PC.DEC_Y + PC.DEC_R * np.sin(a)), c) for a in t]); d.line([tuple((q - [int(x0), int(y0)]) * z) for q in proj(ph, rim)], fill="#ff40ff")
    for u in range(int(x0) // 50 * 50 + 50, int(x1), 50): d.text(((u - int(x0)) * z, 2), str(u), fill="#ffff00"); d.line(((u - int(x0)) * z, 0, (u - int(x0)) * z, 8), fill="#ffff00")
    for v in range(int(y0) // 50 * 50 + 50, int(y1), 50): d.text((10, (v - int(y0)) * z - 5), str(v), fill="#ffff00"); d.line((0, (v - int(y0)) * z, 8, (v - int(y0)) * z), fill="#ffff00")
    im.save(sortie, quality=92); print(ph, sortie, im.size, (int(x0), int(y0)))
if __name__ == "__main__":
    vue("n961pg", -1, "r3/ext/tp_pg.jpg"); vue("n330kt", 1, "r3/ext/tp_kt.jpg"); vue("fhahf554", 1, "r3/ext/tp_hf.jpg"); vue("n960dh", 1, "r3/ext/tp_dh.jpg")
