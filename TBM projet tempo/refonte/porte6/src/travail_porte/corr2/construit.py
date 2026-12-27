# bl construit.py : porte_essai.py tel quel (controles d'entree, .blend), avec l'image HANDLE HERE et l'objet nomme PP_ETIQUETTE_PRISE. L'image est ecrite avant par : $PY -c "...; pieces6_prise.dessine(sortie/decors)"
import glob as _g; T="H:/TBM 980/TBM 960/TBM projet tempo/"; _v=_g.glob
_g.glob=lambda p,**k: _v(p,**k) or _v(T+"refonte/porte6/sortie/decors/"+p.rsplit("/",1)[-1])
s=open(T+"refonte/porte6/src/travail_porte/corr2/porte_essai.py",encoding="utf-8").read(); a="bpy.ops.wm.save_as_mainfile("; assert s.count(a)==1
exec(compile(s.replace(a,"bpy.data.objects['ETIQUETTE_PP_ETIQUETTE_PRISE'].name='PP_ETIQUETTE_PRISE'; bpy.data.objects['PP_ETIQUETTE_PRISE']['groupe']='PORTE_PILOTE'; "+a),"porte_essai.py","exec"))
