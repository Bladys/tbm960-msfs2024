import sys
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
def patch(f, R):
    b = open(W + f, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n")
    for a, c in R:
        assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, c)
    open(W + f, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print("ok", f, len(R))
patch("src/fuselage/cuire_fus.py", [
    ('def normales(me):\n', '''# poignees, boutons, loquets et verins : ils bougent par rapport a leur porte, leur ombre ne doit pas rester sur la garniture ou la tole
LEVIERS = {g for g in K.GROUPES if g.startswith(("PC_LEVIER", "PC_BOUTON", "PP_LEVIER", "PP_BOUTON", "PP_CORDON", "SOUTE_LOQUET", "SOUTE_GACHETTE", "SOUTE_VERIN", "VERIN_CAB", "GPU_LOQUET", "GPU_GACHETTE", "ISSUE_POIGNEE", "ISSUE_CACHE"))}


def normales(me):
'''),
    ('''        lots = [([o for o in objs if ensemble(o) == e], [o for o in TOUT if ensemble(o) == e and o["atlas"] in JEUX]) for e in sorted({ensemble(o) for o in objs})]
''', '''        lots = []
        for e in sorted({ensemble(o) for o in objs}):
            voisins = [o for o in TOUT if ensemble(o) == e and o["atlas"] in JEUX]; cibles = [o for o in objs if ensemble(o) == e]
            lots += [([o for o in cibles if o["os"] not in LEVIERS], [o for o in voisins if o["os"] not in LEVIERS]), ([o for o in cibles if o["os"] in LEVIERS], voisins)]
''')])
