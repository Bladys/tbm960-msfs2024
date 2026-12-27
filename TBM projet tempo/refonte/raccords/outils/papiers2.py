"""Seconde mise a jour de INTEGRATION.md (faite une fois, 25/12)."""
import os
f = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "INTEGRATION.md")); t = open(f, encoding="utf-8").read()
def ch(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
ch("- **`admis=NOM,NOM`** : à donner quand une équipe a retiré exprès un nœud, une animation ou un composant. Sans cela, la preuve le compte comme perdu et s'arrête : c'est voulu.\n",
"""- **`admis=NOM,NOM`** : à donner quand une équipe a retiré exprès un nœud ou une animation, ou changé exprès un comportement. Sans cela, la preuve s'arrête : c'est voulu. Le redonner à l'étape 6.8.
- **Sans `reprend`**, une étape demandée est refaite en entier, cuissons comprises (plusieurs heures pour 1.4 et 2.1). Après un arrêt, ajouter `reprend` : les planches déjà cuites sont gardées.
- Refaire une étape rend périmées celles qui en dépendent ; `reprend` les refait. Il ne voit pas une source changée : redemander alors l'étape par son numéro.
- **Essai rapide** (`ATLAS=1024`) : toujours dans un autre `base=`. Un dossier ne garde qu'une définition, et un essai n'est jamais posé dans `refonte/avion/projet`.
""")
ch("La version stable est refusée.\n", "Tout doit être dans `refonte`. La version stable est refusée, même par un chemin relatif ou un lien.\n")
ch("`construire_fus.py … pieces= vues=`.", "`construire_fus.py … pieces= vues=`.") if False else None
ch("1. Construire tous les modules (1.1) : `outils/construire_tout.py`, trois places.", "1. Dessiner les étiquettes (`dessiner_fus.py`) et construire tous les modules (1.1) : `outils/construire_tout.py`, trois places.")
ch("4. Étiquettes, `f_finit`,", "4. Étiquettes redessinées et rangées sur leur planche ; 1.5 s'arrête si une étiquette construite n'a pas de dessin. `f_finit`,")
ch("chaîne du train avant (`t_*`) ;", "chaîne du train avant (étiquettes dessinées en 2.3 ; 2.6 met `TBM960_FUSELAGE.blend` à côté du train, sans quoi le ventre provisoire resterait sous la vraie peau : poser le fuselage, 1.9, avant 2.6) ;")
ch("poids total ≤ 1,02 Go avec le cockpit fini.", "poids total ≤ 1 100 Mo, visée 1 065, avec le cockpit fini (5.3 refuse au-dessus de 1 100 et signale au-dessus de 1 065).")
open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(f + ".neuf", f); print("INTEGRATION.md a jour")
