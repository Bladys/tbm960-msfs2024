# essai prive : construit avec G.RACCORD_FREIN a sa place de la photo b, sans toucher au fichier commun ; memes arguments que construire.py
import sys, os; sys.dont_write_bytecode=True
CO=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','commun')); sys.path.insert(0,CO)
import chemin, cotes_aile as G
print('avant',G.RACCORD_FREIN); G.RACCORD_FREIN=type(G.RACCORD_FREIN)([80.35,G.ESSIEU[1]+4.15,G.A_JAMBE+3.75]) if not hasattr(G.RACCORD_FREIN,'shape') else G.P3(80.35,G.ESSIEU[1]+4.15,G.A_JAMBE+3.75)
print('essai',G.RACCORD_FREIN); f=os.path.join(CO,'construire.py'); exec(compile(open(f,encoding='utf-8').read(),f,'exec'),dict(__name__='__main__',__file__=f))
