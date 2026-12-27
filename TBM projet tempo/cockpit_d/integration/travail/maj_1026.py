import os
def maj(f, paires):
    s=open(f,encoding='utf-8').read()
    for a,b in paires:
        assert s.count(a)==1,(f,s.count(a),a[:60]); s=s.replace(a,b)
    open(f+'.neuf','w',encoding='utf-8',newline='\n').write(s); os.replace(f+'.neuf',f)
s=open('JOURNAL.md',encoding='utf-8').read()
i=s.index('## OÙ EN EST-ON'); j=s.index('## Pause du 24/12')
haut='''## OÙ EN EST-ON (25/12, 10 h 26)

- **Copie 4 : prête à compiler**, contrôlée à 10 h 24, tout est conforme. Zones prises : coque 9 h 31, planche_centre 10 h 00 (avec la plaque), planche_cotes 9 h 07, console 9 h 58, volants (cartes de 9 h 34), plafond (cartes de 9 h 12), sièges 9 h 36.
- **Pour la copie 5** : console relivrée à 10 h 25 (bandes étirées de la face avant corrigées) ; second dépôt de la coque (grain du cuir, pare-soleil).
- Après la compilation par le coordinateur : `PY controle.py compile`.
- **Intégration finale** répétée sur `refonte/avion/projet`, dans `final/`. Mode d'emploi dans LISEZMOI.

'''
s=s[:i]+haut+s[j:]
s=s.rstrip('\n')+'''
- 10 h 24 — Chaîne complète finie sur la copie 4 : **« RESULTAT : tout est conforme »**. 21 cartes comparées aux livraisons, 0 défaut. Plafond : couleur `7912db03797f382a`, relief `0677af854609288a`. Volants : couleur `e9cf82798e0a2273`, relief `f91b574cdff6de29`, identiques et en 4096. Les cartes COMP sont réduites en 2048, comme dans les copies d'avant. 2 061 780 triangles, 86 matières, 996 Mo de textures dont 289 pour le poste.
- 10 h 25 — Console relivrée après l'export (quatrième cuisson, face avant). Pas prise : la copie 4 est d'un seul tenant et contrôlée ; ce sera pour la copie 5.
'''
open('JOURNAL.md.neuf','w',encoding='utf-8',newline='\n').write(s); os.replace('JOURNAL.md.neuf','JOURNAL.md')
maj('LISEZMOI.md',[("## Intégration finale, sur la refonte\n","""### Outils ajoutés le 25/12

- `SANS_EXPORT=1 bash outils/reprend.sh` : tout refaire sur le dernier export, sans Blender.
- `outils/empreintes.py` (appelé par `controle.py`) : compare chaque carte livrée par les zones à celle de la copie ; détail dans `journaux/empreintes.txt`.
- Plaque d'immatriculation : `integre.py` ajoute `[VPainting03]` au `panel.cfg` du poste si la pièce `CEN_006_IMMAT` est livrée, et donne une alerte sinon.
- `ESSAI_COPIE_4.md` : les 67 gestes à faire en jeu, avec les poses de caméra.

## Intégration finale, sur la refonte
""")])
b=open('BUDGET.md',encoding='utf-8').read()
