W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
def patch(f, R):
    b = open(W + f, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n")
    for a, c in R:
        assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, c)
    open(W + f, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print("ok", f, len(R))
patch("src/visionneur.py", [
    ('q2=("texture.BLANC_NEUTRE", "TBM960_EMPENNAGE", 1024, 1024, "q"), d2=("texture.BLANC_NEUTRE", "TBM960_OUVRANTS", 1024, 1024, "d"))',
     'q2=("texture.BLANC_NEUTRE", "TBM960_EMPENNAGE", 1024, 1024, "q"), d2=("texture.BLANC_NEUTRE", "TBM960_OUVRANTS", 1024, 1024, "d"),\n            e2=("texture.BLANC_NEUTRE", "TBM960_ETIQUETTES", 2048, 256, "e"), i2=("texture.BLANC_NEUTRE", "TBM960_IMMATRICULATION_APERCU", 1024, 256, "i"))'),
    ('    if l in ("e", "i"):  ', '    if l[0] in "ei":     '),
    ('''        for nom, v in (("rugosite", 90), ("metal", 0), ("nx", 128), ("ny", 128)): ajoute(l, nom, Image.new("L", (8, 8), v), 8, 90)
        ajoute(l, "occlusion", couleur.getchannel("A"), tc, 84); continue
''', '''        for nom, v in (("rugosite", 90), ("metal", 0), ("nx", 128), ("ny", 128))[:2 if partage else 4]: ajoute(l, nom, Image.new("L", (8, 8), v), 8, 90)
        if not partage: ajoute(l, "occlusion", couleur.getchannel("A"), tc, 84)
        continue
'''),
    ('"q": "q2", "d": "d2"}.items()', '"q": "q2", "d": "d2", "e": "e2", "i": "i2"}.items()')])
patch("src/fuselage/etiquettes_fus.py", [
    ('q[..., 3] = a; Image.fromarray(q).save(os.path.join(SORTIE, "TBM960_IMMATRICULATION_APERCU_ALBD.png"))',
     '''q[..., 3] = a; Image.fromarray(q).save(os.path.join(SORTIE, "TBM960_IMMATRICULATION_APERCU_ALBD.png"))
    q[..., :3] = (8, 8, 9); Image.fromarray(q).save(os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE)) + ".BLANC_NEUTRE", "TBM960_IMMATRICULATION_APERCU_ALBD.png"))      # noire sur l'avion blanc, comme le demande livery.cfg''')])
patch("src/paquet.py", [
    ('''            if f.endswith((".png", ".png.xml")) and os.path.isdir(''', '''            if f.endswith((".png", ".png.xml")) and "APERCU" not in f and os.path.isdir('''),])
