from PIL import Image, ImageDraw
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; V = R + "travail/porte_pilote/vues/"
def z(im, c, k, g, s, pas=50):
    t = im.crop(c).resize((int((c[2] - c[0]) * k), int((c[3] - c[1]) * k)), 3).point(lambda v: int(255 * (v / 255) ** g)); D = ImageDraw.Draw(t)
    for x in range((c[0] // 10 + 1) * 10, c[2], 10): D.line([((x - c[0]) * k, 0), ((x - c[0]) * k, 14 if x % pas == 0 else 6)], fill="red"); (x % pas == 0) and D.text(((x - c[0]) * k + 2, 12), str(x), fill="red")
    for y in range((c[1] // 10 + 1) * 10, c[3], 10): D.line([(0, (y - c[1]) * k), (14 if y % pas == 0 else 6, (y - c[1]) * k)], fill="red"); (y % pas == 0) and D.text((16, (y - c[1]) * k - 5), str(y), fill="red")
    t.save(V + s, quality=92); print(t.size)
z(Image.open(R + "recherche/portes/n330kt_ml_pil.jpg").convert("RGB"), (0, 480, 480, 660), 4, 2.2, "zp330.jpg")
z(Image.open(R + "recherche/portes/t980_pilote_z.jpg").convert("RGB"), (120, 510, 560, 660), 4.4, .8, "zp980.jpg")
z(Image.open(V + "hls_bas.jpg").convert("RGB"), (350, 330, 1200, 600), 2.3, 1.0, "zphls.jpg")
