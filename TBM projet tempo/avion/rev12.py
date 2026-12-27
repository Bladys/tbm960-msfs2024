W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
def patch(f, R):
    b = open(W + f, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n")
    for a, c in R:
        assert t.count(a) == 1, (f, t.count(a), a[:110]); t = t.replace(a, c)
    open(W + f, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print("ok", f, len(R))
patch("src/fuselage/cuire_fus.py", [
    ('''def ensemble(o):
    """Ouvrant auquel appartient la piece : premier groupe mobile sous le fuselage."""
    g = o["os"]
''', '''# pieces vues seulement depliees, loin de leur place porte fermee : elles ne s'ombrent qu'elles-memes
SEULS = ("ESC_MARCHE", "ESC_BARRES", "MP_", "RAMPE", "VERIN_CAB", "SOUTE_VERIN", "CABLE_CAB")


def ensemble(o):
    """Ouvrant auquel appartient la piece : premier groupe mobile sous le fuselage."""
    g = o["os"]
    if g.startswith(SEULS): return g
'''),
    ('"SOUTE_LOQUET", "SOUTE_GACHETTE", "SOUTE_VERIN", "VERIN_CAB", "GPU_LOQUET"', '"SOUTE_LOQUET", "SOUTE_GACHETTE", "GPU_LOQUET"'),
    ("# poignees, boutons, loquets et verins : ils bougent", "# poignees, boutons et loquets : ils bougent")])
