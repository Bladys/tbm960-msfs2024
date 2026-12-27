import os
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_equipement.py"; s = open(F, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
r('"EQ_RADAR_COLLIER", triangles=900,', '"EQ_RADAR_COLLIER", triangles=860,')
r('"EQ_RADAR_QUEUE", triangles=560,', '"EQ_RADAR_QUEUE", triangles=500,')
r('C = [(-l / 2, -.25), (l / 2, -.25)]', 'C = [(-l / 2, -.045), (l / 2, -.045)]')      # la ferrure s'arrête dans sa semelle : elle ne traverse plus la peau ni le longeron
r('mat = F.bloc(profil_mat(1.075), -.30, z1,', 'mat = F.bloc(profil_mat(1.075), -.045, z1,')
open(F + ".bord", "w", encoding="utf-8", newline="\n").write(s); os.replace(F + ".bord", F); print("ok equipement")
