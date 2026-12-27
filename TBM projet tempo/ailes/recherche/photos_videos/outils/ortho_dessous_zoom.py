import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
from ortho_dessous import *
x=np.load(C+'riat_cam2.npy'); R=B+'TBM700A_XO125_RIAT2019_dessous_train_rentre_6720.jpg'
for n,y0,y1,a0,a1 in (('racine',.45,2.25,4.28,6.12),('milieu',2.2,4.0,4.30,6.0),('externe',3.95,5.3,4.05,5.8),('bout',5.0,6.42,4.38,5.85)):
    vue(R,x[:7],rotR,x[7],x[8],'G','zoom_RIAT_G_'+n,'TBM 700A no 125, LEFT wing from below, '+n+' - FLAPS AT TAKE-OFF (about 10 deg), gear up',mm=1.0 if n!='racine' else 1.1,a0=a0,a1=a1,y0=y0,y1=y1,ga=.8)
