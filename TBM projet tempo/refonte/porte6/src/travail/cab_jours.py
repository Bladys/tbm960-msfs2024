"""jours.py, inchange, sur la scene d'essai (parois neuves + meubles cales + poste nu).   python cab_jours.py <avant|apres> <k/n>"""
import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src/travail"); e,kn=sys.argv[1:3]; sys.argv=sys.argv[:1]
import cab_vue
s=open(T+"refonte/porte6/jours.py",encoding="utf-8").read(); a=s.index("S=Scene("); b=s.index("\n",a)
s=s.replace('n.startswith(("SIE_"','n not in ("SIE_023_01","SIE_023_02") and n.startswith(("SIE_"')      # le creux du masque reste : il ferme la garniture
a=s.index("S=Scene("); b=s.index("\n",a)
s=s[:a]+"S=cab_vue.charge(%s,plus=('AILE_GAUCHE','AILE_DROITE'),garde=garde)"%(e=="apres")+s[b:]
sys.argv=["jours.py",T+"cockpit_d/integration/final/projet/",T+"refonte/porte6/img/cabine/jours_"+e,kn]; exec(compile(s,"jours","exec"))
