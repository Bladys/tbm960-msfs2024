# photo e (jambe droite, retournee en gauche) : modele pose avec la camera calee ; et reperage 3D des points de la photo
import ch, sys, numpy as np
sys.path[:0] = [ch.W + "travail/aile/jambe"]
import cale as CL, cam_e as CE
Q = np.load(ch.W + "travail/aile/jambe/cam_e.npy"); CAM, AM = Q[:7], float(Q[7])
def pix(P): return CE.pj(np.asarray(P, float), CAM)      # (u, h, d) -> pixels de la photo d'origine, profondeur
def rayon(uv):
    x, y, v = CE.cadre(CAM); W, H = CE.W, CE.H; X = W - uv[0]; return CAM[3:6], (X - W / 2) / CAM[6] * x + (H / 2 - uv[1]) / CAM[6] * y + v
if __name__ == "__main__":
    f = sys.argv[1]; am = float(sys.argv[2]) if len(sys.argv) > 2 else AM; CL.charge(ch.U + f + ".npz"); CL.fais("e", dict(amorti=am), (340, 340, 560, 570), 6, ch.U + "ref/e_%s_%.2f.png" % (f, am))
