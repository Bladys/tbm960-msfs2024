F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/peindre_train.py"
t = open(F, "rb").read().decode("utf-8")
a = '''        for z_ in (pr_, ma_):
            ca_ = ndimage.binary_dilation(z_ & (ao < .80), np.ones((3, 3))) & z_; ok_ = (num >= 0) & ~ca_ & (ao > .5); d_, i_ = ndimage.distance_transform_edt(~ok_, return_indices=True); ca_ &= d_ < 14; ao[ca_] = ao[i_[0][ca_], i_[1][ca_]]
        del P_, zo_, d_, i_
'''
b = '''        for f_, z_ in ((est("soute_blanc"), pr_), (ma_, ma_)):
            ca_ = ndimage.binary_dilation(f_ & z_ & (ao < .80), np.ones((3, 3))) & f_ & z_; d_, i_ = ndimage.distance_transform_edt(~(f_ & ~ca_ & (ao > .5)), return_indices=True); ca_ &= d_ < 14
            for q_ in (ao, c0, orm0): q_[ca_] = q_[i_[0][ca_], i_[1][ca_]]
        del P_, zo_, d_, i_
'''
assert t.count(a) == 1; t = t.replace(a, b)
a = "a une occlusion nulle, qui bavait hors du contour en tirets d'un texel : on y prolonge l'occlusion de la peau visible"; assert t.count(a) == 1
t = t.replace(a, "a une occlusion nulle et une teinte de crasse, qui bavaient hors du contour en tirets d'un texel : on y prolonge la peau visible")
open(F, "wb").write(t.encode("utf-8")); print("ecrit")
