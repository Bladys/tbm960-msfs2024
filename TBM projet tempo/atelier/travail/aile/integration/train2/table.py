# famille.npz -> bloc TABLE de mouv_aile_jambe.py : onze noeuds tous les pouces, onze enfoncements ; et controle de la reconstruction
import numpy as np, ch
z = np.load(ch.U + "ref/famille.npz"); V, Q = z["V"], z["Q"]; n = Q.shape[1] - 1; k = n // 12
def noeuds(P): s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; x = np.linspace(0, s[-1], 13)[1:-1]; return np.stack([np.interp(x, s, P[:, i]) for i in range(3)], 1)
N = np.stack([noeuds(Q[np.argmin(abs(V - .1 * i))]) for i in range(11)])
TXT = "TABLE = np.array([\n" + ",\n".join("    [" + ", ".join(("%.3f" % q).rstrip("0").rstrip(".") for q in R.ravel()) + "]" for R in N) + "], float).reshape(11, 11, 3)"
if __name__ == "__main__": print(len(TXT), N.shape); print(TXT[:400])
