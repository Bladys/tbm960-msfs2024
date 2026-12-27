import ch, sys
from remplace import fais
import table
s = open(ch.W + "aile/mouv_aile_jambe.py", encoding="utf-8").read().replace("\r\n", "\n"); a = s.index("TABLE = np.array(["); b = s.index(".reshape(11, 11, 3)", a) + len(".reshape(11, 11, 3)")
if __name__ == "__main__": fais({"mouv_aile_jambe.py": [(s[a:b], table.TXT)]}, essai="essai" in sys.argv)
