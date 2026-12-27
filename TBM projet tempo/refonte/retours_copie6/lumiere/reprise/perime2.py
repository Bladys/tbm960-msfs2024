# perime2.py : le chemin de l'export (sous-programme « applique »), avec un raccord perime : la ligne doit ressortir
import subprocess,sys,os,re
p=subprocess.run([sys.executable,"-X","utf8","-c","import sys;sys.path.insert(0,'cockpit_d/socle');import ensemble as E;E.SORT='refonte/retours_copie6/lumiere/reprise/perime';E.applique('refonte/porte6/avant_montage/retours6_casquette/texture/CKP_COQUE_COMP.png','coque','refonte/retours_copie6/lumiere/reprise/perime/sortie.png')"],capture_output=True,text=True,encoding="utf-8"); print(repr(p.stdout), p.stderr[-300:])
