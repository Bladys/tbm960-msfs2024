# essai avec le contour et l'axe corriges de la porte du coffre (en memoire seulement, aucun fichier commun modifie) : corrige.py construire_fus.py|voir_fus.py|collisions_fus.py -- arguments du programme
import sys, os
SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/"; sys.path.insert(0, SRC); sys.dont_write_bytecode = True
import cotes_fuselage as F
if os.environ.get("CORRIGE"):
    F._PAN["soute"] = (1, 95, [(-75.85, 8.03), (-91.10, 7.70), (-90.65, -14.06), (-75.50, -13.63)], [2.4, 2.2, 2.7, 2.7]); F.AXES["PORTE_SOUTE"] = ((24.763, 8.283, -79.0), (25.326, 7.805, -90.6), -112.0)
elif os.environ.get("AXE"):
    F.AXES["PORTE_SOUTE"] = ((24.644, 8.142, -79.0), (25.335, 7.974, -90.6), -115.0)
f = SRC + os.environ["PROG"]; s = open(f, encoding="utf-8").read(); s = s.replace('os.path.join(ICI, "photos_fus.json")', '"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/coffre/photos_moi.json"')
sys.path.append("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/coffre"); s = s.replace('if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pieces_fus_%s.py" % m)):', 'if m != "faux_capot" and not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pieces_fus_%s.py" % m)):')
if os.environ.get("LUM"):
    s = s.replace("pose(ETAT)\nTYPES", """pose(ETAT)
for q in json.loads(SC.get("feux", "[]")):
    if q["genre"] == "coffre":
        l = bpy.data.objects.new("FEU", bpy.data.lights.new("FEU", "POINT")); SC.collection.objects.link(l); l.location = (VB3 @ (Vector(q["p"]) + Vector(q["dir"]) * .5)) * IN; l.data.energy = float(os.environ["LUM"]); l.data.color = (1, .93, .78); l.data.shadow_soft_size = .02
TYPES""", 1)
exec(compile(s, f, "exec"), dict(__file__=f, __name__="__main__"))
