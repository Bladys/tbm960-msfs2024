G = dict(PORTE_GAUCHE=100); D = dict(PORTE_DROITE=100)
exec(compile(open(RACINE + "avion/revue/travail_nez/maille.py", encoding="utf-8").read(), "maille", "exec"), globals())
try:
    maille("CAPOT_INF", (-45.0, -60.0)); maille("CAPOT_AV_INF", (-22.0, -30.0))
except Exception as x: print("MAILLE ERREUR", repr(x), flush=True)
def cache(nom, oui=True):
    n = 0
    for o in bpy.data.objects:
        if o.name.split(".")[0] == nom: o.hide_render = oui; o.hide_viewport = oui; n += 1
    print("CACHE", nom, oui, n, flush=True); bpy.context.view_layer.update()
quoi("907:690,915:680,900:625,875:650,855:667,1270:880,1230:860,880:165,1030:600", "m12", (0, -22, -58), (.15, -1, .15), 40, ratio=.8, avec_sol=False)
quoi("530:342,528:531,512:530,460:300,560:420,700:316", "n08", (17, -2, -34), (.70, .10, -.70), 34, ratio=.65, ROTATION_HELICE=18)
quoi("780:905,1000:920,1200:930,1158:885,1142:366,42:427,822:819", "n06", (16, -2, -26), (.95, .12, .20), 44, ratio=.65, ROTATION_HELICE=18)
quoi("660:60,620:380,970:380,550:382,1030:410,470:320,560:342,450:380,1130:380,200:400,1400:400", "n03", (0, -19, -8), (.05, -.05, 1), 34, ratio=.6, ROTATION_HELICE=36)
quoi("930:850,900:840,960:860", "n01", (0, 0, 4), (.92, .10, .38), 46, ratio=.7, ROTATION_HELICE=0)
quoi("300:95,200:100,400:90", "n04", (4, -19, -14), (.60, .05, .80), 40, ratio=.65, ROTATION_HELICE=36)
vue("q03_pas195_r24", (0, 0, 2), (.70, .12, .70), 96, ratio=.9, soleil=(.6, .6, .6), ROTATION_HELICE=24)
vue("q04_pas861_r48", (0, 0, 2), (.70, .12, .70), 96, ratio=.9, soleil=(.6, .6, .6), ROTATION_HELICE=48, pas=86.1)
vue("q05_pas-93_r0", (0, 0, 2), (.70, .12, .70), 96, ratio=.9, soleil=(.6, .6, .6), ROTATION_HELICE=0, pas=-9.3)
etire(True)
for n in ("874", "877"): calee("c_v" + n, VIDEO[n], None, 1.35, soleil=(.8, .45, .2), avec_sol=False, PORTE_GAUCHE=100, ROTATION_HELICE=0)
cache("PEAU_FEUILLURE")
calee("c_v877_sans", VIDEO["877"], None, 1.35, soleil=(.8, .45, .2), avec_sol=False, PORTE_GAUCHE=100, ROTATION_HELICE=0)
etire(False)
vue("q02_sans_feuillure_ferme", (18, 2, -74), (.98, .10, .05), 26, ratio=.8, soleil=(.8, .5, .3))
cache("PEAU_FEUILLURE", False)
vue("q07_pied_861", (0, 9, -1), (.75, .45, .45), 16, ratio=.8, soleil=(.6, .6, .6), ROTATION_HELICE=0, pas=86.1)
vue("q08_pied_-93", (0, 9, -1), (.75, .45, .45), 16, ratio=.8, soleil=(.6, .6, .6), ROTATION_HELICE=0, pas=-9.3)
vue("q10_face_pale", (0, 28, -2), (.98, .10, .20), 40, ratio=1.0, soleil=(.9, .5, .3), ROTATION_HELICE=0, pas=86.1)
