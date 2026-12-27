from PIL import Image, ImageDraw
V = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/vues/"
im = Image.open(V + "hls_bas.jpg").convert("RGB"); print(im.size)
def zone(c, k, nom, pas=50):
    z = im.crop(c).resize((int((c[2] - c[0]) * k), int((c[3] - c[1]) * k)), 3); D = ImageDraw.Draw(z)
    for x in range((c[0] // pas + 1) * pas, c[2], pas): X = (x - c[0]) * k; D.line([(X, 0), (X, z.height)], fill=(0, 160, 255), width=1); D.text((X + 2, 2), str(x), fill="blue")
    for y in range((c[1] // pas + 1) * pas, c[3], pas): Y = (y - c[1]) * k; D.line([(0, Y), (z.width, Y)], fill=(0, 160, 255), width=1); D.text((2, Y + 1), str(y), fill="blue")
    z.save(V + nom, quality=88)
zone((350, 330, 900, 1010), 2.6, "da.jpg"); zone((800, 330, 1350, 900), 2.7, "db.jpg")
