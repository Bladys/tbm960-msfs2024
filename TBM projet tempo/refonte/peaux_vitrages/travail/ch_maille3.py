L = [("""    from scipy import ndimage as ND
    SP = ND.minimum_filter(ND.maximum_filter(SP, (1, 5), mode="nearest"), (1, 5), mode="nearest")      # pas""", """    glisse = lambda Z, f: f([np.pad(Z, ((0, 0), (2, 2)), mode="edge")[:, d:d + Z.shape[1]] for d in range(5)], axis=0); SP = glisse(glisse(SP, np.max), np.min)      # pas""")]
