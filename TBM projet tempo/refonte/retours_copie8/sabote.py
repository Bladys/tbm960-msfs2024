import sys,os
os.chdir("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/comportements"); sys.path[:0]=[".","outils"]; sys.dont_write_bytecode=True
import essais as Es, memoire_poste as M
Es.range_banc=lambda *a,**k:None
G=list(M.GARDEES)
for nom in ("rien","MEM_E1","MEM_E9","MEM_S4","MEM_D3"):
    M.GARDEES[:]=[x for x in G if x[0]!=nom]; Es.SORTIE.clear(); Es.VOLS.clear(); Es.BILAN.clear(); f=Es.principal(["memoire"]); print("sans",nom,":",f,"faute(s)")
