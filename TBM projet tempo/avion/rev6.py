W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
def patch(f, R):
    b = open(W + f, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n")
    for a, c in R:
        assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, c)
    open(W + f, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print("ok", f, len(R))
patch("patch_avion.py", [
    ('alias="TBM960_FUSELAGE"\n', 'alias="TBM960_FUSELAGE"\n; couleur de l\'immatriculation [D] : une livree peut la remplacer dans son livery.cfg\nvpainting_parameter.0="TBM960_IMMAT_COULEUR,white"\n'),
    ("""('name = "Capot blanc"', 'name = "Blanc neutre"')])""", """('name = "Capot blanc"', 'name = "Blanc neutre"\\n\\n[Panel_DynamicParameters]\\n; [D] immatriculation noire sur l\\'avion blanc\\nparam.0 = "TBM960_IMMAT_COULEUR,black"')])""")])
