import os
FD = os.environ["FDW"]
f = FD + "/pieces_aile_equipement.py"; s = open(f, encoding="utf8").read()
def rempl(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
rempl("texte de la plaquette en deux bandes de 1,06 in", "texte de la plaquette, à .05 in du bord, en deux bandes de 1,01 in")
rempl('_sur(PLAQ[0], PLAQ[1] + da * .52, "h")', '_sur(PLAQ[0], PLAQ[1] + da * .495, "h")')
rempl("l=PLAQ[2], h=1.06,", "l=PLAQ[2] - .10, h=1.01,")
open(f, "w", encoding="utf8").write(s)
f = FD + "/dessins_aile_equipement.py"; s = open(f, encoding="utf8").read()
rempl("d.rounded_rectangle((.05 * U, .05 * U, i.width - .05 * U, i.height - .05 * U), .13 * U,", "d.rounded_rectangle((.065 * U, .065 * U, i.width - .065 * U, i.height - .065 * U), .12 * U,")
rempl('bandes(i, dossier, "eq_placard_carburant", BLANC, 1.06)', 'k = round(.05 * U); bandes(i.crop((k, k, i.width - k, i.height - k)), dossier, "eq_placard_carburant", BLANC, 1.01)')
open(f, "w", encoding="utf8").write(s)
