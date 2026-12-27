from PIL import Image
R = r"C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\tool-results" + "\\"
for n, t in (("image-88f45fb5cbff711e2495d766dcf486baeefbe517f10169209e123afbfcd73ef0.png", "930_6_support_de_la_barre"), ("image-6c90a41e75fb5278afc01d6523f9443f401611f6eda784ddd2d6bfc4138300d6.webp", "930_7_barre_du_capot")):
    im = Image.open(R + n).convert("RGB"); im.save("pause_2412/retour_2512/%s.png" % t); print(t, im.size)
