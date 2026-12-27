import json
B = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/cabine_parois/"
def rem(f, L, dos="src/"):
    s = open(B + dos + f, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    open(B + dos + f, "w", encoding="utf-8", newline="\n").write(s)
s = open(B + "src/bloc_hublot.py", encoding="utf-8").read(); i = s.index("D_TEINTE = -1.15"); assert s.startswith("LEVRE_H = ")
s = '''#   Dehors : filet clair, tranche grise sous la glace, second filet clair (FILET_H, TRANCHE_H, LEVRE_H) [M] N330KT, N961PG ; au-dela, un bord noir : du dehors on ne voit que lui. Dedans : quatre gradins clairs a travers la vitre teintee,
#   la vitre bordee d'un filet noir et d'un jonc, la commande de teinte en relief, puis une embrasure lisse et claire qui remonte a la garniture [M] EB237652 (F-HAHF), N960MR, [P] Daher
GRADINS = [(-.228, -.510), (-.330, -.640), (-.165, -.700), (-.125, -.865), (.010, -.905), (.17, -1.06)]      # bord noir vu du dehors, puis marche blanche, contremarche grise, marche blanche et bourrelet gris arrondi, de la glace exterieure au dos de la vitre teintee [P] N960MR 08, Daher 18, guide 22 et 23
''' + s[i:]; open(B + "src/bloc_hublot.py", "w", encoding="utf-8", newline="\n").write(s)
rem("bloc_cadre.py", [
 ('''    for g, H, fi in ((leger(k, courbe(c), .016, 5.0, plan=.016), LEVRE_H, ["zp_gradin"]), (leger(k, c, .045, 5.0, plan=.035), GRADINS, ["zp_gradin", "zp_gradin_gris", "zp_gradin", "zp_gradin_gris"])):''',
  '''    for g, H, fi in ((bord_filet(nom)[1], TRANCHE_H, [GRIS]), (leger(k, courbe(c), .045, 5.0, plan=.014), GRADINS[:2], ["noir_mat"]), (leger(k, c, .045, 5.0, plan=.035), [(-.316, -.645)] + GRADINS[2:], ["zp_gradin", "zp_gradin_gris", "zp_gradin", "zp_gradin_gris"])):'''),
 ("        if H is GRADINS: t = un(", "        if m == 5: t = un("),
 ('"""encadrement d\'un hublot en nappes : la levre claire et les quatre gradins clairs derriere la vitre teintee ;', '"""encadrement d\'un hublot en nappes : la tranche grise vue de dehors a travers la glace et le bord noir qui la suit ; les quatre gradins clairs derriere la vitre teintee ;'),
])
rem("rustines.py", [
 ('''    if "OUV_GARNI = " in s:                       # deja publie : on remplace ma version precedente
        s = entre(s, "#   Dehors : joint noir, puis tranche grise", "\\n\\ndef nappe_boucle(", lis(os.path.join(SRC, "bloc_hublot.py")).rstrip("\\n") + "\\n", "hublot"); s = entre(s, "def cadre_hublot(", "\\n\\ndef joint_hublot(", lis(os.path.join(SRC, "bloc_cadre.py")).rstrip("\\n") + "\\n", "cadre"); return s
    s = entre(s, "#   Dehors : joint noir, puis tranche grise",''', '''    s = entre(s, "#   Dehors : filet clair, tranche grise sous la glace, second filet clair (FILET_H",'''),
], "outils/")
json.dump([["Encadrement de hublot : tranche grise et gradins sombres derrière la glace, puis, dedans, congé clair et lisse qui rejoint la garniture sans bourrelet ; pavé tactile qui règle l'opacité",
            "Encadrement de hublot : tranche grise vue du dehors, quatre gradins clairs derrière la vitre teintée, jonc poli, embrasure claire et lisse qui rejoint la garniture ; commande de teinte en relief"]], open(B + "src/pieces_fus_vitrage.py.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
