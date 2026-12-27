# -*- coding: utf-8 -*-
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_caisse.py"; t=open(F,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:100]); t=t.replace(a,b)
r('"Couronnes de diodes des deux feux du toit", "[E]"','"Couronnes de diodes ambre des deux feux du toit", "Forme et couleur [E] ; la planche A montre un reflet doré"')
r('"Toit : tôle blanche à bords biseautés, repliée sur le pan avant et sur le chanfrein arrière", "Planches A, B et C"','"Toit : tôle blanche à bords biseautés, repliée sur le pan avant et sur le chanfrein arrière, avec un larmier au-dessus de la grille arrière", "Planches A, B et C ; larmier de 1 mm en saillie [E]"')
r('"Tracé G.PORTE ; bord tombé de 14 mm [E]"','"Tracé G.PORTE ; liseré contre le coin noir, planches A et B ; bord tombé de 14 mm [E]"')
r('"G.COIN_AV, G.ANNEAU_AV ; planches A et B"','"G.COIN_AV, G.ANNEAU_AV ; planches A et B ; épaisseur de l\'anneau et embase [E]"')
r('"G.COIN_AR, G.ANNEAU_AR ; languette lue sur la planche B seule"','"G.COIN_AR, G.ANNEAU_AR ; languette lue sur la planche B seule ; épaisseur de l\'anneau et embase [E]"')
r('"Planche C ; crochet [E]"','"Planche C, nervures d\'après la planche A ; crochet et angle d\'ouverture [E]"')
open(F,"w",encoding="utf-8",newline="\n").write(t); print("ok")
