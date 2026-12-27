import sys; sys.argv = ["x"]
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/")
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import m1 as M
# calage du genou : la photo est quelques px plus bas que le rendu
for dy in (0, -6):
    print("decalage y", dy)
    for n, U, W in (("gauche, bord fourche", [(418, 712), (415, 705), (413, 700), (411, 690), (407, 683)], (.36, .40)), ("gauche, bord plaque", [(420, 712), (428, 705), (429, 698), (430, 690)], (.42, .515)), ("droite, bord plaque", [(527, 712), (524, 705), (522, 700), (518, 690)], (.42, .44)), ("droite, bord fourche", [(529, 712), (531, 705), (534, 700), (540, 690)], (.42,)), ("plaque bas", [(423, 760), (440, 787), (480, 790), (505, 770)], (.50,)), ("plaque cotes", [(423, 730), (518, 720), (513, 745)], (.485,))):
        for w in W: print("  %-22s w %.3f" % (n, w), [(round(float(a), 3), round(float(b) - M.LB, 3)) for a, b in M.inv([(x, y + dy) for x, y in U], w)])
