import ch, sys
from remplace import fais
PU = [("zip(STATIONS, (2.6, 3.4, 4.0), (.20, .95, .20), (.5, .35, .5))", "zip(STATIONS, (2.6, 3.4, 4.0), (.20, .95, .50), (.5, .35, .5))"),
      ("_marche(.047, 17, -164.10, -151.86)", "_marche(.047, 17, -164.10, -151.80)")]
if __name__ == "__main__": fais({"pieces_aile_puits.py": PU}, essai="essai" in sys.argv)
