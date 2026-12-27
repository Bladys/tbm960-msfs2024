from PIL import Image, ImageDraw
im = Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/TBM960_N330KT_2024-04-09_6000.jpg").convert("RGB")
Z = dict(cone=(180, 2100, 780, 2500), derive=(5000, 900, 5600, 1300), loquets=(1700, 2200, 2700, 2700), verrou=(2150, 2150, 2750, 2550), antennes=(3300, 1450, 4500, 1750), vitre=(3250, 1650, 3750, 2050))
o = []
for n, c in Z.items(): q = im.crop(c); k = 600 / q.size[0]; o.append((n, c, q.resize((600, int(q.size[1] * k)), Image.LANCZOS)))
H = max(q.size[1] for *_, q in o); P = Image.new("RGB", (1830, 2 * H + 40), "white"); d = ImageDraw.Draw(P)
for i, (n, c, q) in enumerate(o): x, y = (i % 3) * 610, (i // 3) * (H + 20); P.paste(q, (x, y + 14)); d.text((x, y), "%s %s" % (n, c), fill="black")
P.save("kt_reperes.png"); print(P.size)
