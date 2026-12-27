import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/train/outils")
from remplace import remplace
remplace("pieces_train_trappes.py", [(
"""        A(bloc([(.21, .05), (.95, .05), (1.14, -.14), (1.14, .14 - l), (.95, -l - .05), (.21, -l - .05)] if k == 1 else adouci([(.21, .03), (.78, .11), (1.14, -.09), (1.14, .22 - l), (.95, -l - .18), (.21, -l - .03)], [0, .06, .06, .06, .06, 0]), .128, .182, c=.018, fin=BLANC), a)          # son dos clair se voit de dehors, entre les noeuds de la porte : trois petites fenetres claires [V]
""",
"""        if k == 1: A(bloc([(.21, .05), (.95, .05), (1.14, -.14), (1.14, .14 - l), (.95, -l - .05), (.21, -l - .05)], .128, .182, c=.018, fin=BLANC), a)          # son dos clair se voit de dehors, entre les noeuds de la porte : trois petites fenetres claires [V]
        else:          # derriere, la plaque suit le bord de l'encoche : plus large, elle ressortait dans la fente et sous la peau, qui descend moins vite que l'axe ; dehors tout est noir, sauf les trois fenetres, tenues par une bande claire cachee aux deux bouts [V]
            A(peint(bloc([(.21, .03), (.757, .03), (.94, -.153), (.94, .153 - l), (.757, -l - .03), (.21, -l - .03)], .128, .182, c=.018, fin=BLANC), lambda x, y, z: z < .17 and x > .222, NOIR), a)
            A(bloc([(.213, -.10), (.335, -.10), (.335, .10 - l), (.213, .10 - l)], .120, .132, c=0, fin=BLANC), a)
""")])
remplace("pieces_train_roue.py", [
("(1.30, 6.80), (1.60, 6.65), (1.82, 6.443), (2.00, 6.19), (2.139, 5.915), (2.171, 5.868),", "(1.30, 6.80), (1.459, 6.734), (1.60, 6.65), (1.717, 6.553), (1.82, 6.443), (1.915, 6.321), (2.00, 6.19), (2.072, 6.059), (2.139, 5.915), (2.171, 5.868),"),
("sous r = 4,7 et dedans [E].\"\"\"", "sous r = 4,7 et dedans [E]. Sur l'epaule, un point de plus entre deux releves : aucune cassure de plus de 9 degres.\"\"\""),
("P = PNEU_EXT[:18]; return", "P = PNEU_EXT[:22]; return"), ("NOEUDS = PNEU_EXT[10:18]; FLANC", "NOEUDS = PNEU_EXT[14:22]; FLANC"), ("S = _surface(PNEU_EXT[5:18]); q = Piece()", "S = _surface(PNEU_EXT[5:22]); q = Piece()")])
remplace("cuisson.py", [('"mastic_porte": .05,', '"mastic_porte": 0,'), ('"ventre_noir": .03,', '"ventre_noir": 0,')])
remplace("patine.py", [("F.teinte(ch * marche(Y, 11.2, 12.4) * (Y < 13) * .25, (.160, .110, .060), .22)", "F.teinte(ch * marche(Y, 11.8, 12.4) * marche(Y, 13.3, 12.7) * .10, (.160, .110, .060), .20)      # trace de joint, fondue des deux cotes : jambe detendue, une coupure nette donnait un tube en deux tons")])
