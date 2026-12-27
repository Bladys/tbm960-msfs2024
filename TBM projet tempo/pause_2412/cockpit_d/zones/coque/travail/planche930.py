from PIL import Image
D="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/references_930/"
def feuille(noms, f, c=2, L=900):
    I=[Image.open(D+n).convert("RGB") for n in noms]; I=[i.resize((L,int(L*i.height/i.width)),Image.LANCZOS) for i in I]; h=max(i.height for i in I); r=(len(I)+c-1)//c; S=Image.new("RGB",(L*c,h*r))
    for k,i in enumerate(I): S.paste(i,((k%c)*L,(k//c)*h))
    S.save(f,quality=88); print(f,S.size)
feuille(["14_porte_pilote.jpg","15_vitre_gauche.jpg","12_pare_soleil_montant_compas.jpg","13_pare_soleil_pilote.jpg"],"images/f930_a.jpg")
feuille(["22_cabine_vers_poste.jpg","23_plafond_entier.jpg","27_siege_gauche_porte_console.jpg","36_place_droite_bas_de_planche.jpg"],"images/f930_b.jpg")
