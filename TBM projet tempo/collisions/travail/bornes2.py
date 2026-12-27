import sys
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/collisions/travail"]
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from bornes import b
b("TBM960_MOTEUR",[{}],["BOUCHON"])
b("TBM960_FUSELAGE",[{},{"TRAPPE_GPU":99}],["PRISE","GPU","OXY"])
G={"TRAIN_PRINCIPAL_G":0,"AMORTISSEUR_PRINCIPAL_G":1.3336}
b("TBM960_TRAIN_GAUCHE",[G],None)
b("TBM960_TRAIN_DROIT",[{"TRAIN_PRINCIPAL_D":0,"AMORTISSEUR_PRINCIPAL_D":1.3336}],None)
b("TBM960_TRAIN",[{"TRAIN_AVANT":11.24}],None)
