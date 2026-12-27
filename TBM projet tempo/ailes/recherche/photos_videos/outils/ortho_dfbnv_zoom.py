import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
from ortho_dessous import *
x=np.load(C+'fb_cam.npy'); S=B+'TBM940_D-FBNV_2025-09-24_dessous_train_sorti_4032.jpg'
for n,y0,y1,a0,a1 in (('racine',.45,2.35,4.28,6.2),('milieu',2.2,4.15,4.30,6.1),('externe',4.0,6.42,4.35,5.95)):
    vue(S,x[:7],rotF,x[7],x[8],'D','zoom_DFBNV_D_'+n,'TBM 940 D-FBNV, RIGHT wing from below, '+n+' (flaps TO, gear down)',mm=1.3,a0=a0,a1=a1,y0=y0,y1=y1,ga=.6)
