L = [("""    for j in range(TH.shape[1]):
        if j <= jm: TH[:, j] += bosse("AV", 9) * (float(f("AV", min(aj[j], a0))) - tav)
        else:
            TH[:, j] += bosse("MI", 16) * (float(f("MI", max(aj[j], a2))) - tmi)
            if j > ja: TH[:, j] += bosse("AR", 28) * (float(f("AR", aj[j])) - tar)
""", """    TH[:, :jm + 1] += bosse("AV", 9)[:, None] * (f("AV", np.minimum(aj[:jm + 1], a0)) - tav); TH[:, jm + 1:] += bosse("MI", 16)[:, None] * (f("MI", np.maximum(aj[jm + 1:], a2)) - tmi); TH[:, ja + 1:] += bosse("AR", 28)[:, None] * (f("AR", aj[ja + 1:]) - tar)
"""), ("theta_joint(tr, a), float); aj = AA[ix[\"AV\"]]", "theta_joint(tr, a), float); aj = AA[ix[\"AV\"]].copy()")]
