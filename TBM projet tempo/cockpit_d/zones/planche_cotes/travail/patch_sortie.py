# le depot dans sortie/ se fait d'un coup, en fin de cuisson : jamais une forme basse et des cartes de deux passages differents
import os
S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/"
def une(t,a,b): assert t.count(a)==1,(t.count(a),a[:90]); return t.replace(a,b)
c=open(S+"construit.py",encoding="utf-8").read()
c=une(c,'    if "volumes" in a: livre_formes()\n','    if "volumes" in a and not os.path.exists(Z + "/sortie/texture/CKP_PLANCHE_B_ALBD.png"): livre_formes()      # des que des cartes existent, seul cuit.py depose, forme et cartes ensemble\n')
open(S+"construit.py.neuf","w",encoding="utf-8").write(c); os.replace(S+"construit.py.neuf",S+"construit.py")
q=open(S+"cuit.py",encoding="utf-8").read()
q=une(q,'tex = Z_ + ("/sortie/texture" if taille == 4096 else "/travail/texture_%d" % taille)','tex = Z_ + "/travail/texture_%d" % taille')
q=une(q,'finalise(ZONE); MA.texturee("CKP_PLANCHE_B", tex)\nif "livre" in a: K.livre_formes((("BAS", "bas"),))\n','''finalise(ZONE)
if "livre" in a:                                         # tout est pret a cote, puis change de nom d'un coup : sortie/ n'est jamais a moitie ecrit
    import shutil
    K.livre_formes((("HAUT", "haut"),)); d = Z_ + "/sortie/texture/"; os.makedirs(d, exist_ok=True); N = ["CKP_PLANCHE_B_%s.png" % x for x in ("ALBD", "COMP", "NORM")]
    for n in N: shutil.copyfile(tex + "/" + n, d + n + ".neuf")
    for n in N: os.replace(d + n + ".neuf", d + n)
    MA.texturee("CKP_PLANCHE_B", Z_ + "/sortie/texture"); K.livre_formes((("BAS", "bas"),)); print("depot complet a", time.strftime("%H:%M:%S"), flush=True)
else: MA.texturee("CKP_PLANCHE_B", tex)
''')
open(S+"cuit.py.neuf","w",encoding="utf-8").write(q); os.replace(S+"cuit.py.neuf",S+"cuit.py"); print("ok")
