M = [
 ('H = H * np.minimum(1, .10 / np.maximum(e, 1e-6)); C1 = contour_mastic(H)', 'H = H * np.minimum(1, .10 / np.maximum(e, 1e-6)); H = np.array([H[max(0, q - 2):q + 3].min() for q in range(len(H))]); H = np.convolve(np.pad(H, 3, mode="edge"), np.array([1, 2, 3, 4, 3, 2, 1]) / 16, "valid"); C1 = contour_mastic(H)      # hauteur sans saut : au bout coupé de la queue elle passait de .02 à .09 in et le cordon y faisait une épine'),
 ('+ ["antenne_noire"] * (len(prof) - 6)', '+ ["noir_brillant"] * (len(prof) - 6)      # noir brillant : reflets nets du sol et du soleil [P] F-HEGM, F-HAHF'),
 ('R = revolution(prof, 64, "antenne_noire", fins=fins, ang0=0.0)', 'R = revolution(prof, 64, "noir_brillant", fins=fins, ang0=0.0)'),
]
