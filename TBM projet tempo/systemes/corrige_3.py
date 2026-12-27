import os
p = "H:/TBM 980/TBM 960/TBM projet tempo/systemes/assemble.py"; s = open(p, encoding="utf-8", newline="").read(); assert "POSTE_VIBRATION" not in s
a = 'ecrit(p, s); print("TBM960_POSTE.xml : fichier %d" % len(s))'; assert s.count(a) == 1
s = s.replace(a, '''v = ["\\t\\t<!-- La planche tremble : TBM960_VIB_X et _Y, en millimetres, viennent des systemes (TBM960_HELICE.xml). Mouvements de 5 mm de part et d'autre, repos au milieu -->", '\\t\\t<Component ID="POSTE_VIBRATION">']
for axe in "XY": v += ['\\t\\t\\t<UseTemplate Name="ASOBO_GT_Anim_Template">', "\\t\\t\\t\\t<ANIM_NAME>POSTE_VIB_%s</ANIM_NAME>" % axe, "\\t\\t\\t\\t<ANIM_CODE>(L:1:TBM960_VIB_%s, number) 10 * 50 +</ANIM_CODE>" % axe, "\\t\\t\\t\\t<ANIM_LAG>0</ANIM_LAG>", "\\t\\t\\t</UseTemplate>"]
v += ["\\t\\t</Component>"]
if "POSTE_VIBRATION" not in s: assert s.count("\\t</CompileBehaviors>") == 1; s = s.replace("\\t</CompileBehaviors>", nl.join(v) + nl + "\\t</CompileBehaviors>"); print("   raccord : vibration de la planche")
''' + a)
open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p)
p = "H:/TBM 980/TBM 960/TBM projet tempo/systemes/source.py"; s = open(p, encoding="utf-8", newline="").read(); a = '("TAB_LUM", 70), '; assert s.count(a) == 1 and "TAB_UNITES" not in s; s = s.replace(a, a + '("TAB_UNITES", 0), ')
open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p)
p = "H:/TBM 980/TBM 960/TBM projet tempo/essai_2312/cfg_070.py"; s = open(p, encoding="utf-8", newline="").read(); a = 'G = source.GARDEES + [("TAB_UNITES", 0)]'; assert s.count(a) == 1; s = s.replace(a, "G = source.GARDEES"); open(p, "w", encoding="utf-8", newline="").write(s); print("ok")
