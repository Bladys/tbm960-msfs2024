import re
p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/paquet/corriger2.py"; s=open(p,encoding="utf-8").read()
# 1. le degivrage reste disponible (verdict du contradicteur)
a=re.search(r'\n \("prop_deice_available=1 [^\n]*\n', s); assert a; s=s[:a.start()]+"\n"+s[a.end():]
# 2. identifiants d'animation et batterie dans l'helice : retires
i=s.index("# identifiant fixe de chaque animation"); s=s[:i]
s+='''# etat de depart : dans le modele commun, car ces deux elements appartiennent a l'avion et non a l'helice
remplace("common/model/exterior.xml", [
 ("<!-- Noeud vide auquel s'accrochent les pieces. Meme contenu que interior.xml [D] page SimObject Model XML and CFG Setup -->",
  "<!-- Noeud vide auquel s'accrochent les pieces [D] page SimObject Model XML and CFG Setup. interior.xml : meme modele, sans comportements -->"),
 ("\\t</LODS>\\n</ModelInfo>", """\\t</LODS>
\\t<CompileBehaviors version="2">
\\t\\t<Include ModelBehaviorFile="Asobo_EX1\\\\Index.xml"/>
\\t\\t<Include ModelBehaviorFile="Asobo_EX1\\\\DefaultConfig.xml"/>
\\t\\t<Include ModelBehaviorFile="ASOBO_EX1\\\\ExteriorDefs.xml"/>
\\t\\t<!-- Ni protection ni poste de pilotage dans cet avion : si l'etat de depart pose des protections (0 cales, 1 cache moteur, 2 pitot, 3 statique, 5 antennes, 6 et 7 autres),
\\t\\t     elles sont retirees ici. Un cache moteur laisse en place empecherait le demarrage [D] page Preflight, forum officiel fils 11258, 18315 et 18620 -->
\\t\\t<Component ID="DEPART_PROTECTIONS">
\\t\\t\\t<UseTemplate Name="ASOBO_Update_Template">
\\t\\t\\t\\t<UPDATE_FREQUENCY>1</UPDATE_FREQUENCY>
\\t\\t\\t\\t<UPDATE_CODE>
\\t\\t\\t\\t\\t(A:COVER ON:0, Bool) if{ 0 (&gt;A:COVER ON:0, Bool) }
\\t\\t\\t\\t\\t(A:COVER ON:1, Bool) if{ 0 (&gt;A:COVER ON:1, Bool) }
\\t\\t\\t\\t\\t(A:COVER ON:2, Bool) if{ 0 (&gt;A:COVER ON:2, Bool) }
\\t\\t\\t\\t\\t(A:COVER ON:3, Bool) if{ 0 (&gt;A:COVER ON:3, Bool) }
\\t\\t\\t\\t\\t(A:COVER ON:5, Bool) if{ 0 (&gt;A:COVER ON:5, Bool) }
\\t\\t\\t\\t\\t(A:COVER ON:6, Bool) if{ 0 (&gt;A:COVER ON:6, Bool) }
\\t\\t\\t\\t\\t(A:COVER ON:7, Bool) if{ 0 (&gt;A:COVER ON:7, Bool) }
\\t\\t\\t\\t</UPDATE_CODE>
\\t\\t\\t</UseTemplate>
\\t\\t</Component>
\\t\\t<!-- Demarreur commande alors que la batterie est coupee : la batterie est mise en marche. Le reste du temps, le joueur en garde la maitrise -->
\\t\\t<Component ID="DEPART_BATTERIE">
\\t\\t\\t<UseTemplate Name="ASOBO_Update_Template">
\\t\\t\\t\\t<UPDATE_FREQUENCY>2</UPDATE_FREQUENCY>
\\t\\t\\t\\t<UPDATE_CODE>(A:GENERAL ENG STARTER:1, Bool) (A:ELECTRICAL MASTER BATTERY:1, Bool) ! and if{ 1 (&gt;K:MASTER_BATTERY_ON) }</UPDATE_CODE>
\\t\\t\\t</UseTemplate>
\\t\\t</Component>
\\t</CompileBehaviors>
</ModelInfo>""")])
'''
open(p,"w",encoding="utf-8",newline="\n").write(s)
