M = [
 ("z = np.linspace(0, .4, 81); z = z[np.argmin(np.stack([nacelle(PEAU.point(Q, q * o)) for q in z]) < 0, 0)]", "z = np.linspace(0, .4, 81); de = np.stack([nacelle(PEAU.point(Q, q * o)) for q in z]) < 0; z = np.where(de.all(0), .4, z[np.argmin(de, 0)])"),
]
