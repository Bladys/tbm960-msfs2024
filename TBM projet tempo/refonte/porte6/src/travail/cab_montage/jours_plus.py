# jours_essai.py <avant|apres> <k/n> : jours.py INCHANGE, sur la scene d'essai
import sys, os, runpy
T_="H:/TBM 980/TBM 960/TBM projet tempo/"
os.environ["ESSAI"]=sys.argv[1]; k=sys.argv[2]
E="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail/cab_montage/"; sys.path.insert(0,E); sys.dont_write_bytecode=True
import montage
os.makedirs(E+"jours",exist_ok=True)
sys.argv=["jours.py",montage.PR,E+"jours_plus/"+os.environ["ESSAI"],k]
c=open(T_+"refonte/porte6/jours.py",encoding="utf-8").read(); i=c.index("TETES=dict("); j=c.index("\n",i); c=c[:i]+"TETES=dict(allee_mil=(0,.62,-5.0),allee_ar=(0,.60,-5.8),siege_ar_g=(.30,.40,-5.95),siege_ar_d=(-.30,.40,-5.95),siege_av_g=(.30,.45,-4.75),siege_av_d=(-.30,.45,-4.75))"+c[j:]; exec(compile(c,"jours","exec"))
