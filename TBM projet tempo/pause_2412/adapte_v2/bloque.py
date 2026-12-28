# bloque.py : dans la COPIE, met de cote (nom.bloque) les scripts qui agissent hors du projet, et pose a leur place un message d'arret. Rien n'est perdu.
import os
T="H:/TBM 960 V2/TBM 960/TBM projet tempo/"; H="H:/TBM 960 V2/TBM 960/HORS_DU_DOSSIER/"
L=[(T+"pause_2412/github/"+f,"envoi vers le depot GitHub du projet d'origine") for f in("envoie.sh","pousse.sh","enregistre.sh","enregistre2.py","enregistre3.py","ajoute.sh","cherche_id.py")]
L+=[(T+"pause_2412/disque/"+f,"menage des disques C: et D:") for f in("efface_caches.py","nettoie_c.py","vers_d.py","base_d.py")]
L+=[(T+"pause_2412/copie_v2/copie.py","copie du projet"),(T+"pause_2412/pose_copie7.sh","pose deja faite, une seule fois"),(T+"refonte/outils/garde_jeu.ps1","endort et reveille tous les Blender du PC, y compris ceux du projet d'origine"),(T+"fus3/arrete_base.ps1","arrete des Blender qui peuvent appartenir au projet d'origine"),(T+"refonte/retours_copie6/console/repare/garde.sh","arrete des Blender qui peuvent appartenir au projet d'origine"),(T+"essai_2312/garde.sh","lit et ecrit les donnees memorisees de l'avion, dont le numero SimBrief"),(H+"remets_les_raccourcis.ps1","remplace par TBM projet tempo\\outils_v2\\refait_les_raccourcis.ps1")]
for p,r in L:
    if not os.path.exists(p): print("absent :",p[-60:]); continue
    if os.path.exists(p+".bloque"): print("deja :",p[-60:]); continue
    os.rename(p,p+".bloque"); m="BLOQUE DANS LA V2 : "+r+". Voir AGENTS.md, chapitre 8."
    t={"py":'import sys\nprint("%s"); sys.exit(9)\n'%m.replace("\\","/"),"sh":'#!/bin/bash\necho "%s" >&2; exit 9\n'%m.replace("\\","/"),"ps1":"Write-Output '%s'; exit 9\r\n"%m.replace("'","''")}[p.rsplit(".",1)[1]]
    open(p,"w",encoding="utf-8",newline="").write(t); print("bloque :",p[-60:])
