"""RIGHT outer wing of the TBM 700A no 125 from below (RIAT 2019), to compare with the left one : which marks exist on one side only"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
from ortho_dessous import *
x=np.load(C+'riat_cam2.npy'); R=B+'TBM700A_XO125_RIAT2019_dessous_train_rentre_6720.jpg'
vue(R,x[:7],rotR,x[7],x[9],'D','zoom_RIAT_D_bout','TBM 700A no 125, RIGHT wing from below, bout - FLAPS AT TAKE-OFF (about 10 deg), gear up',mm=1.0,a0=4.38,a1=5.85,y0=5.0,y1=6.42,ga=.8)
