"""Pas du gaufrage : photo ramenee dans le plan du flanc, transformee de Fourier."""
import sys; sys.path.insert(0, 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/outils')
from cam import *
def aplat(n, a0, a1, y0, y1, pas=.01, x=22.70, axe='x', y_=None):
    w, h = CAM[n]['taille']; k = 2.0; im = np.asarray(photo(n, 0, 0, w, h, k), float)
    a = np.arange(a0, a1, -pas); y = np.arange(y1, y0, -pas); A, Y = np.meshgrid(a, y); P = np.stack([np.full(A.size, x), Y.ravel(), A.ravel()], 1); U = proj(n, P); return np.stack([map_coordinates(im[..., i], [U[:, 1] * k - .5, U[:, 0] * k - .5], order=1, mode='nearest').reshape(A.shape) for i in range(3)], -1)
if __name__ == '__main__':
    for n, z in (('877', (-60.6, -62.6, -4.6, -1.6)), ('877', (-60.4, -62.0, -4.4, -2.0)), ('874', (-60.6, -62.4, -4.0, -1.6)), ('906', (-60.6, -62.6, -4.6, -1.6)), ('854', (-60.6, -62.6, -6.0, -1.6)), ('877', (-60.4, -62.8, .55, 1.2)), ('864', None)):
        if z is None: continue
        B = aplat(n, *z).mean(-1); B = B - B.mean(); H = np.hanning(B.shape[0])[:, None] * np.hanning(B.shape[1])[None]; F = np.abs(np.fft.fftshift(np.fft.fft2(B * H, (2048, 2048)))); f = np.fft.fftshift(np.fft.fftfreq(2048, .01)); FX, FY = np.meshgrid(f, f)
        m = (np.abs(FY) > 4) & (np.abs(FY) < 9) & (np.abs(FX) < 2.0) & (FY > 0); i = np.unravel_index((F * m).argmax(), F.shape); m2 = (np.abs(FX) > 4) & (np.abs(FX) < 9) & (np.abs(FY) < 1.5) & (FX > 0); j = np.unravel_index((F * m2).argmax(), F.shape)
        print(n, z, 'pas vertical %.4f (inclinaison %.1f deg)' % (1 / np.hypot(FX[i], FY[i]), np.degrees(np.arctan2(FX[i], FY[i]))), 'pas axial %.4f (%.1f deg)' % (1 / np.hypot(FX[j], FY[j]), np.degrees(np.arctan2(FY[j], FX[j]))), 'rapport des amplitudes %.2f' % (F[j] / F[i]))
    L = [Image.fromarray(np.clip(aplat(n, -60.2, -63.2, -3.4, -1.4), 0, 255).astype(np.uint8)).resize((900, 600), 3) for n in ('877', '874')]; cote(L).save(D + '/img/aplat.png')
