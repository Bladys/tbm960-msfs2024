W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
def patch(f, R):
    b = open(W + f, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n")
    for a, c in R:
        assert t.count(a) == 1, (f, t.count(a), a[:110]); t = t.replace(a, c)
    open(W + f, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print("ok", f, len(R))
patch("src/fuselage/exportation.py", [
    ('''        o = self.SRC[nom]; l = o["atlas"]; n = self.partie(nom, self.VIS[nom]); me = n.data
''', '''        o = self.SRC[nom]; l = o["atlas"]; n = self.partie(nom, np.ones(len(o.data.polygons), bool) if self.entier and not q else self.VIS[nom]); me = n.data
'''),
    ('''self.PPI, self.MASQUE = {}, {}
''', '''self.PPI, self.MASQUE = {}, {}; self.entier = False      # entier : le niveau 0 garde aussi ses faces cachees
''')])
patch("src/fuselage/exporter_fus.py", [
    ('''if "tout" not in ARGS: visibilite()
''', '''E.entier = True                                                                  # niveau 0 complet : la camera se promene dans la cabine ; les faces cachees sont retirees a partir du niveau 1 (14 m)
if "tout" not in ARGS: visibilite()                                              # "tout" : essai rapide, aucune face retiree
'''),
    ('''blender --background --python exporter_fus.py -- <dossier du projet> [dossier de cache]
''', '''blender --background --python exporter_fus.py -- <dossier du projet> [dossier de cache] [tout]
''')])
