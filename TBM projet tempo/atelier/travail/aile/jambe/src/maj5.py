# mouvement : anneau cale, nouvelle table lissee
import numpy as np, re
R='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/'
T=np.load(R+'travail/aile/jambe/boucle4.npy'); v,Q=T[:,0],T[:,1:]; w=np.where(np.isin(v.round(1),(.6,.7)),3.0,1.0)
L=np.stack([np.polyval(np.polyfit(v,Q[:,k],3,w=w),v) for k in range(8)],1)
F=R+'aile/mouv_aile_jambe.py'; s=open(F,encoding='utf-8').read()
i=s.index('ANNEAU, T_ANNEAU ='); j=s.index('LONGUEUR = 13.5')
s=s[:i]+'''GUIDE, AXE_GUIDE = np.array([2.10, 2.995, .872]), np.array([.172, .983, -.062])          # centre et axe de l'anneau blanc, repere du compas superieur : (u, distance a l'axe haut le long du bras, vers l'avant) [M] contour de l'anneau cale sur la photo Daher b a .5 px pres
R_GUIDE, L_GUIDE = (.65, .737), .604                                                     # rayons et longueur de l'anneau [M] idem
ANNEAU, T_ANNEAU = np.array([2.194, 3.002, 1.235]), np.array([.239, .966, .098])         # le flexible y passe colle a la paroi exterieure [M] photo Daher b
PINCE, T_PINCE = np.array([3.45, G.COMPAS_B0[1] - G.Y_BAS_FUT + .42, 3.66]), np.array([.06, -.973, -.221])      # collier P du bas, amortisseur detendu [P]
LONGUEUR = 13.0'''+s[j+len('LONGUEUR = 13.5'):]
i=s.index('TABLE = np.array(['); j=s.index('_t = np.linspace(0, 1, 91)'); l=['['+', '.join('%.3f'%x for x in r)+']' for r in L]
s=s[:i]+'TABLE = np.array([\n    '+', '.join(l[:3])+',\n    '+', '.join(l[3:6])+',\n    '+', '.join(l[6:9])+',\n    '+', '.join(l[9:])+'])\n'+s[j:]
s=re.sub(r'REL = np\.array\(\[.*?\]\)( +#.*)?\n','REL = np.array([(2.30, .29, 7.07), (2.34, .12, 7.41), (2.44, -.29, 8.06), (2.57, -.83, 8.65), (2.70, -1.40, 8.84), (2.83, -2.05, 8.70), (2.95, -2.63, 8.02), (3.07, -3.13, 6.92), (3.20, -3.53, 5.54), (3.32, -4.03, 4.49), (3.42, -4.53, 3.98)])      # boucle relevee sur la photo b\n',s,count=1)
s=s.replace('    """centre et axe de l\'anneau pour un enfoncement v"""','    """passage du flexible dans l\'anneau et sa direction pour un enfoncement v"""').replace("TABLE = np.array([\n","TABLE = np.array([\n")
s=s.replace("    lo, hi = .6, 1.5\n","    lo, hi = .5, 1.6\n")
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
