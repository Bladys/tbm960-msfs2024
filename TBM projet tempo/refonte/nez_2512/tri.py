import sys
from PIL import Image, ImageDraw, ImageOps
from concurrent.futures import ThreadPoolExecutor as T
G={"portes":"porte_pilote/images/apres_m13 porte_pilote/images/apres_a2 porte_pilote/images/apres_p980 porte_pilote/images/apres_voyants porte_cabine/images/t4_r_ho_cabine porte_cabine/images/t4_r_dh_cabine porte_cabine/images/t4_r_hf_cabine porte_cabine/images/b23_crochet porte_cabine/images/b23_coin_av escalier_coffre/images/apres_photo_ho_escalier escalier_coffre/images/apres_photo_ho_soute escalier_coffre/images/apres_loin_13".split(),
"ext":"peaux_vitrages/juge/s/z_porte peaux_vitrages/juge/s/z_coffre peaux_vitrages/juge/s/z_toit peaux_vitrages/juge/s/z_karnez_g peaux_vitrages/juge/s/z_ar peaux_vitrages/juge/r/m_pb_g peaux_vitrages/juge/r/m_pb_d peaux_vitrages/juge/r/m_cone peaux_vitrages/juge/r/g_capot peaux_vitrages/juge/r/m_hub_g peaux_vitrages/images/t5_av_droit peaux_vitrages/images/t5_ventre".split(),
"queue":"empennage_equipements/images/t6_queue_3m empennage_equipements/images/r_hf_queue empennage_equipements/images/r_pg_queue empennage_equipements/images/t6_boudin_haut empennage_equipements/images/t6_feu empennage_equipements/images/t6_antenne ailes/juge/images/v1/VOLET ailes/juge/images/v1/RAIL_C ailes/juge/images/v0/BOUT ailes/juge/images/v0/PHOTO ailes/juge/images/v0/DESSUS ailes/juge/images/v1/derriere_volet_2m".split()}
def lu(p): return ImageOps.pad(Image.open(p+".png").convert("RGB"),(480,300))
for n,L in G.items():
    S=Image.new("RGB",(1920,960)); d=ImageDraw.Draw(S)
    with T(6) as t:
        for i,m in enumerate(t.map(lu,L)): x,y=i%4*480,i//4*320; S.paste(m,(x,y+18)); d.text((x+4,y+3),L[i],fill="yellow")
    S.save("nez_2512/tri_%s.jpg"%n,quality=85)
