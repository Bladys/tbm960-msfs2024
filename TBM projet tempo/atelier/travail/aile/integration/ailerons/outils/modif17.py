import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/outils"]
from remplace import applique
FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(FD + "pieces_aile_saumon.py", [
("np.array([(-17.0, 8.75, .3), (-17.0, 8.75, 2.7), (-17.0, 12.9, 2.7), (-17.0, 12.9, .3)])", "np.array([(-17.0, 8.75, .3), (-17.0, 8.95, 3.1), (-15.6, 14.1, 3.1), (-15.6, 14.1, .3)])"),
("[[(40, 0), (42.4, 0), (42.4, 4), (40, 4)]], NOIR)", "[[(40, 0), (42.8, 0), (42.8, 5.4), (40, 5.4)]], NOIR)"),
("# le voile noir, devant le renvoi, bouche la vue vers l'avant\n", "# le voile noir, devant le renvoi, bouche la vue vers l'avant, jusque sous la peau du dessus\n"),
])
