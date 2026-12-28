# pose AGENTS.md et la notice, et remet d'aplomb les notes de la COPIE que le remplacement d'adresses a rendues fausses
import os,re
V="H:/TBM 960 V2/TBM 960/"; T=V+"TBM projet tempo/"; ICI=os.path.dirname(os.path.abspath(__file__))+"/"; M=V+"HORS_DU_DOSSIER/memoire/"
def lit(p): return open(p,encoding="utf8").read()
def ecrit(p,t): open(p,"w",encoding="utf8",newline="").write(t)
ecrit(V+"AGENTS.md",lit(ICI+"AGENTS.md")); ecrit(V+"A_LIRE_COPIE.md",lit(ICI+"A_LIRE_COPIE.md"))
ecrit(T+"AGENTS.md","# TBM 960 V2\n\nLes consignes complètes sont dans `H:\\TBM 960 V2\\TBM 960\\AGENTS.md` : lis ce fichier en entier avant toute action.\n\nEn deux mots : n'écris que dans `H:\\TBM 960 V2\\TBM 960` (ou son raccourci `H:\\TBM960V2`), jamais dans `H:\\TBM 980`, et demande un « oui » avant de compiler, d'installer, de lancer le jeu, de télécharger ou d'envoyer quoi que ce soit.\n")
ecrit(M+"tbm960-copie-v2.md","---\nname: tbm960-copie-v2\ndescription: \"Ce dossier est la V2, version de travail pour ChatGPT ; l'original est dans H:\\\\TBM 980\\\\TBM 960 et ne doit pas être modifié\"\nmetadata:\n  type: project\n---\n\n`H:\\TBM 960 V2\\TBM 960` est la version de travail pour ChatGPT, rendue indépendante le 27/12/2026. L'original reste dans `H:\\TBM 980\\TBM 960` : ne jamais y écrire. Consignes : `AGENTS.md` à la racine.\n")
t=lit(M+"MEMORY.md"); t,n=re.subn(r"(?m)^- \[Copie de sûreté V2\].*$",lambda m:"- [Version V2](tbm960-copie-v2.md) — ici, `H:\\TBM 960 V2\\TBM 960` : version de travail pour ChatGPT ; ne jamais écrire dans l'original `H:\\TBM 980\\TBM 960`",t); assert n==1
t,n=re.subn(r"(?m)^(- \[Dépôt GitHub privé\].*)$",r"\1 (dépôt du projet d'origine : n'y rien envoyer depuis la V2)",t); assert n==1; ecrit(M+"MEMORY.md",t)
p=T+"pause_2412/REPRISE.md"; t=lit(p); i=t.rfind("- 27/12 21 h 10 : COPIE DE"); assert i>0
t=t[:i]+"- 27/12 22 h 30 : ICI, C'EST LA V2. Copie du projet d'origine (`H:\\TBM 980\\TBM 960`, à ne jamais modifier) rendue indépendante pour ChatGPT : adresses, raccourci `H:\\TBM960V2`, avion `rays-aircraft-tbm960-v2`, scripts dangereux bloqués. Consignes : `H:\\TBM 960 V2\\TBM 960\\AGENTS.md`. Tout ce qui précède raconte le projet d'origine, dont les adresses ont été remplacées par celles d'ici. Rien n'a encore été compilé sous le nom V2.\n"; ecrit(p,t)
print("notes posees")
