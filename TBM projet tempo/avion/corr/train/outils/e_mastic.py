F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/peindre_train.py"
b = open(F, "rb").read(); assert b"\r\n" not in b; t = b.decode("utf-8")
a = '    if nom == "train" and est("mastic_noir").any():'
assert t.count(a) == 1
n = '''    if est("mastic_porte").any():      # la peau cachee sous le mastic a une occlusion nulle, qui bavait hors du contour en tirets d'un texel : on y prolonge l'occlusion de la peau visible, et de meme sur les bords du mastic
        P_ = np.load(os.path.join(T, nom + "_position.npy"))[::-1]; ma_ = est("mastic_porte"); pr_ = np.zeros(num.shape, bool); zo_ = ~ma_ & (num >= 0) & (np.abs(P_ - (P_[ma_].min(0) + P_[ma_].max(0)) / 2) < np.ptp(P_[ma_], axis=0) / 2 + .4).all(2); pr_[zo_] = cKDTree(P_[ma_]).query(P_[zo_], distance_upper_bound=.35, workers=4)[0] < .35
        for z_ in (pr_, ma_):
            ca_ = ndimage.binary_dilation(z_ & (ao < .80), np.ones((3, 3))) & z_; ok_ = (num >= 0) & ~ca_ & (ao > .5); d_, i_ = ndimage.distance_transform_edt(~ok_, return_indices=True); ca_ &= d_ < 14; ao[ca_] = ao[i_[0][ca_], i_[1][ca_]]
        del P_, zo_, d_, i_
'''
t = t.replace(a, n + a)
c = "from PIL import Image\nimport patine as PA\n"; assert t.count(c) == 1; t = t.replace(c, "from PIL import Image\nfrom scipy import ndimage\nfrom scipy.spatial import cKDTree\nimport patine as PA\n")
open(F, "wb").write(t.encode("utf-8")); print("ecrit")
