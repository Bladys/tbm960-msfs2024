from PIL import Image, ImageDraw, ImageFont, ImageOps
from concurrent.futures import ThreadPoolExecutor as T
f=ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf",25)
P={"avancees_1_portes":[("porte_pilote/images/apres_m13","Porte pilote ouverte"),("porte_cabine/images/t4_r_ho_cabine","Grande porte cabine ouverte"),("porte_cabine/images/t4_r_hf_cabine","Porte cabine fermée"),("escalier_coffre/images/apres_photo_ho_escalier","Escalier déplié"),("porte_cabine/images/b23_crochet","Crochet de verrouillage"),("porte_pilote/images/apres_p980","Porte pilote, côté intérieur")],
"avancees_2_fuselage_queue":[("peaux_vitrages/images/t5_av_droit","Fuselage avant droit"),("peaux_vitrages/images/t5_ventre","Ventre et antennes"),("peaux_vitrages/juge/r/m_pb_g","Montant de pare-brise riveté"),("empennage_equipements/images/r_hf_queue","Dérive"),("empennage_equipements/images/t6_queue_3m","Queue vue à 3 m"),("empennage_equipements/images/t6_feu","Feu de queue")],
"avancees_3_ailes":[("ailes/juge/images/v0/DESSUS","Aile vue de dessus"),("ailes/juge/images/v0/BOUT","Bout d'aile et phares"),("ailes/juge/images/v0/PHOTO","Aile et radar"),("ailes/juge/images/v1/RAIL_C","Rail de volet, volet sorti"),("ailes/juge/images/v1/VOLET","Volet sorti"),("empennage_equipements/images/t6_boudin_haut","Dégivrage de la dérive")]}
def lu(e): return ImageOps.fit(Image.open(e[0]+".png").convert("RGB"),(640,480),Image.LANCZOS)
for n,L in P.items():
    S=Image.new("RGB",(1940,1052),(24,25,28)); d=ImageDraw.Draw(S)
    with T(6) as t:
        for i,m in enumerate(t.map(lu,L)): x,y=5+i%3*645,i//3*526; S.paste(m,(x,y+42)); d.text((x+8,y+5),L[i][1],font=f,fill="white")
    S.save("../pause_2412/envois_2512/%s.jpg"%n,quality=91)
