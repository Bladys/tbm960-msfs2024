// Reduction : allege d'un coup tous les triangles d'un module, la ou l'ecart est le plus petit, puis relit l'image et l'eclairage sur la surface d'origine.   csc /o+ /platform:x64 reduction.cs   (C# 5, compilateur livre avec Windows)
//   reduction allege <entree> <sortie> cle=valeur ...      cible=<triangles> ecart=<mm au plus> bord=<poids des bords libres> couture=<poids des coutures de l'image> pli=<degres : au-dela, arete nette> normale=<mm> image=<poids du glissement de l'image : 0,3 = 1 mm de forme vaut 3,3 mm d'image> fils=<n>
//                                                         libre=1 : la topologie peut changer (deux tubes d'une meme case se fondent, un trou se ferme) ; plus juste a nombre de triangles egal, a tous les niveaux au-dela du premier
//   reduction proches <entree> <sortie> normale=<mm> fils=<n>      pour chaque point : le triangle de sa case le plus proche et tourne comme lui, et sa place dans ce triangle (sert a relire image et normale sur la surface d'origine)
//   reduction ecart  <a.tri> <b.tri> <points> <fils>       distance de points pris au hasard sur a jusqu'a la surface b, en mm (.tri : int32 n, puis n fois 9 float32, metres)
// Principe : effondrement d'aretes par erreur quadratique (Garland et Heckbert), en millimetres. L'erreur d'une arete est la plus grande des deux moyennes (celle de chaque bout), jamais diluee dans une grande tole.
// L'image compte aussi : chaque ilot garde, a chaque sommet, les moyennes des applications lineaires de ses triangles ; leur ecart au sommet garde est le glissement que verrait l'oeil (Hoppe 1999, un jeu d'attributs par ilot).
// Les sommets confondus de deux pieces ou de deux ilots d'image ne font qu'un : les deux cotes d'une couture bougent ensemble, aucune fente ne s'ouvre. Bords, coutures et aretes en lame ont leurs propres plans, qui les empechent de reculer.
// entree : int32 sommets, triangles ; float64 positions (m) ; int32 3 sommets par triangle ; float32 3 normales et 3 couples uv par triangle ; int32 case (piece et ilot d'image) ; float32 exigence (1 ; 4 = ecart permis deux fois plus petit) ; float32 couture (part du poids des coutures) ; float32 3 parts du poids de bord (une par arete)
// sortie : int32 sommets, triangles ; float32 positions (m), normales, uv ; int32 triangles, triangle d'origine de chacun ; float32 glissement de l'image au pire (mm sur la surface) ; float32 ecart atteint (mm)
using System; using System.IO; using System.Collections.Generic; using System.Diagnostics; using System.Globalization; using System.Threading.Tasks;

class Arbre                                                                        // triangles d'une case : point le plus proche
{
    readonly double[] X; readonly int[] T; readonly double[] G; readonly int[] O; readonly double[] B; readonly int[] A, C; int nn;      // X sommets (mm), T triangles, G normales unitaires, O triangles de la case
    public Arbre(double[] x, int[] t, double[] g, int[] o)
    {
        X = x; T = t; G = g; O = o; int m = Math.Max(1, o.Length); B = new double[12 * m]; A = new int[2 * m]; C = new int[2 * m]; nn = 1; Coupe(0, 0, o.Length);
    }
    void Coupe(int n, int d, int f)
    {
        double[] l = { 1e30, 1e30, 1e30 }, h = { -1e30, -1e30, -1e30 }, cl = { 1e30, 1e30, 1e30 }, ch = { -1e30, -1e30, -1e30 };
        for (int i = d; i < f; i++) for (int k = 0; k < 3; k++) { double s = 0; for (int j = 0; j < 3; j++) { double v = X[3 * T[3 * O[i] + j] + k]; s += v / 3; if (v < l[k]) l[k] = v; if (v > h[k]) h[k] = v; } if (s < cl[k]) cl[k] = s; if (s > ch[k]) ch[k] = s; }
        for (int k = 0; k < 3; k++) { B[6 * n + k] = l[k]; B[6 * n + 3 + k] = h[k]; }
        int a = 0; for (int k = 1; k < 3; k++) if (ch[k] - cl[k] > ch[a] - cl[a]) a = k;
        if (f - d <= 4 || ch[a] - cl[a] < 1e-9) { A[n] = d; C[n] = f - d; return; }
        double mi = .5 * (cl[a] + ch[a]); int p = d, q = f - 1; while (p <= q) { double s = (X[3 * T[3 * O[p]] + a] + X[3 * T[3 * O[p] + 1] + a] + X[3 * T[3 * O[p] + 2] + a]) / 3; if (s <= mi) p++; else { int z = O[p]; O[p] = O[q]; O[q] = z; q--; } }
        if (p == d || p == f) p = (d + f) / 2; int g = nn; nn += 2; A[n] = g; C[n] = 0; Coupe(g, d, p); Coupe(g + 1, p, f);
    }
    double Loin(int n, double x, double y, double z) { int b = 6 * n; double a = Math.Max(Math.Max(B[b] - x, x - B[b + 3]), 0), c = Math.Max(Math.Max(B[b + 1] - y, y - B[b + 4]), 0), d = Math.Max(Math.Max(B[b + 2] - z, z - B[b + 5]), 0); return a * a + c * c + d * d; }
    // triangle qui rend le plus petit carre de distance + kk (1 - cosinus entre sa normale et n) ; w : poids de ses trois sommets au point le plus proche
    public int Proche(double x, double y, double z, double nx, double ny, double nz, double kk, int[] pile, double[] w, out double dist2)
    {
        double best = 1e30, a, b, c; int r = -1, sp = 0; pile[sp++] = 0; dist2 = 1e30;
        while (sp > 0)
        {
            int n = pile[--sp]; if (Loin(n, x, y, z) >= best) continue;
            if (C[n] > 0) { for (int i = A[n]; i < A[n] + C[n]; i++) { int t = O[i]; double d = Outils.Point(X, T, t, x, y, z, out a, out b, out c), s = d + kk * (1 - G[3 * t] * nx - G[3 * t + 1] * ny - G[3 * t + 2] * nz); if (s < best) { best = s; r = t; w[0] = a; w[1] = b; w[2] = c; dist2 = d; } } }
            else { int g = A[n]; double da = Loin(g, x, y, z), db = Loin(g + 1, x, y, z); if (da < db) { pile[sp++] = g + 1; pile[sp++] = g; } else { pile[sp++] = g; pile[sp++] = g + 1; } }
        }
        return r;
    }
}

static class Outils
{
    // carre de la distance du point au triangle t ; a, b, c : poids des sommets au point le plus proche (Ericson, Real-Time Collision Detection, 5.1.5)
    public static double Point(double[] X, int[] T, int t, double px, double py, double pz, out double wa, out double wb, out double wc)
    {
        int i = 3 * T[3 * t], j = 3 * T[3 * t + 1], k = 3 * T[3 * t + 2]; double ax = X[i], ay = X[i + 1], az = X[i + 2], abx = X[j] - ax, aby = X[j + 1] - ay, abz = X[j + 2] - az, acx = X[k] - ax, acy = X[k + 1] - ay, acz = X[k + 2] - az, apx = px - ax, apy = py - ay, apz = pz - az;
        double d1 = abx * apx + aby * apy + abz * apz, d2 = acx * apx + acy * apy + acz * apz; wa = 1; wb = wc = 0;
        if (d1 > 0 || d2 > 0)
        {
            double bpx = px - X[j], bpy = py - X[j + 1], bpz = pz - X[j + 2], d3 = abx * bpx + aby * bpy + abz * bpz, d4 = acx * bpx + acy * bpy + acz * bpz;
            if (d3 >= 0 && d4 <= d3) { wa = 0; wb = 1; }
            else
            {
                double vc = d1 * d4 - d3 * d2, cpx = px - X[k], cpy = py - X[k + 1], cpz = pz - X[k + 2], d5 = abx * cpx + aby * cpy + abz * cpz, d6 = acx * cpx + acy * cpy + acz * cpz;
                if (vc <= 0 && d1 >= 0 && d3 <= 0) { wb = d1 / Math.Max(d1 - d3, 1e-30); wa = 1 - wb; }
                else if (d6 >= 0 && d5 <= d6) { wa = 0; wc = 1; }
                else
                {
                    double vb = d5 * d2 - d1 * d6, va = d3 * d6 - d5 * d4;
                    if (vb <= 0 && d2 >= 0 && d6 <= 0) { wc = d2 / Math.Max(d2 - d6, 1e-30); wa = 1 - wc; }
                    else if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { wa = 0; wc = (d4 - d3) / Math.Max(d4 - d3 + d5 - d6, 1e-30); wb = 1 - wc; }
                    else { double s = va + vb + vc; if (s > 1e-30) { wb = vb / s; wc = vc / s; wa = 1 - wb - wc; } }
                }
            }
        }
        double x = apx - wb * abx - wc * acx, y = apy - wb * aby - wc * acy, z = apz - wb * abz - wc * acz; return x * x + y * y + z * z;
    }
    public static double[] Normales(double[] X, int[] T, int n, double[] aire)
    {
        double[] G = new double[3 * n]; for (int t = 0; t < n; t++) { double x, y, z; aire[t] = .5 * Normale(X, T[3 * t], T[3 * t + 1], T[3 * t + 2], out x, out y, out z); G[3 * t] = x; G[3 * t + 1] = y; G[3 * t + 2] = z; } return G;
    }
    public static double Normale(double[] X, int a, int b, int c, out double x, out double y, out double z)
    {
        double ux = X[3 * b] - X[3 * a], uy = X[3 * b + 1] - X[3 * a + 1], uz = X[3 * b + 2] - X[3 * a + 2], vx = X[3 * c] - X[3 * a], vy = X[3 * c + 1] - X[3 * a + 1], vz = X[3 * c + 2] - X[3 * a + 2]; x = uy * vz - uz * vy; y = uz * vx - ux * vz; z = ux * vy - uy * vx; double l = Math.Sqrt(x * x + y * y + z * z); if (l > 0) { x /= l; y /= l; z /= l; } return l;
    }
}

static class Reduction
{
    struct Pas { public double c, x, y, z; public int a, b, va, vb; }                // arete candidate : cout (mm carres), place du sommet garde, versions des deux bouts
    static Pas[] H = new Pas[1 << 16]; static int nh;
    static void Pousse(Pas p) { if (nh == H.Length) Array.Resize(ref H, 2 * nh); int i = nh++; while (i > 0) { int q = (i - 1) >> 1; if (H[q].c <= p.c) break; H[i] = H[q]; i = q; } H[i] = p; }
    static Pas Tire() { Pas r = H[0], p = H[--nh]; int i = 0; while (true) { int q = 2 * i + 1; if (q >= nh) break; if (q + 1 < nh && H[q + 1].c < H[q].c) q++; if (p.c <= H[q].c) break; H[i] = H[q]; i = q; } if (nh > 0) H[i] = p; return r; }

    static int nV, nT, vifs; static double[] X, Q, S, G, Aire; static int[] T, V, Tete, Suite, Ver, Marque; static bool[] Mort, Libre; static int tour;      // V : triangles courants ; Q : 10 coefficients par sommet ; S : aire cumulee ; Tete, Suite : coins de chaque sommet

    static void Plan(int v, double a, double b, double c, double d, double w)
    {
        int q = 10 * v; Q[q] += w * a * a; Q[q + 1] += w * a * b; Q[q + 2] += w * a * c; Q[q + 3] += w * a * d; Q[q + 4] += w * b * b; Q[q + 5] += w * b * c; Q[q + 6] += w * b * d; Q[q + 7] += w * c * c; Q[q + 8] += w * c * d; Q[q + 9] += w * d * d;
    }
    static double Erreur(int v, double x, double y, double z)
    {
        int q = 10 * v; double e = x * (Q[q] * x + 2 * (Q[q + 1] * y + Q[q + 2] * z + Q[q + 3])) + y * (Q[q + 4] * y + 2 * (Q[q + 5] * z + Q[q + 6])) + z * (Q[q + 7] * z + 2 * Q[q + 8]) + Q[q + 9]; return Math.Max(e, 0) / Math.Max(S[v], 1e-12);
    }
    static bool Fondre;                                                              // libre=1 : la topologie peut changer (dernier niveau : silhouette seulement)
    static double Plafond;                                                          // au-dela, l'arete attend le seuil suivant
    const double NU = 1.5e-3;                                                      // a ecart egal, les aretes courtes partent d'abord : pas d'eventail de longues aiguilles sur les toles planes
    static double Cout(int a, int b, double x, double y, double z) { double e = Math.Max(Erreur(a, x, y, z), Erreur(b, x, y, z)); return Image ? e + Glisse(a, b, x, y, z, false) : e; }

    // image : par sommet, une fiche par ilot (et par bord quand un tube deroule se referme sur lui-meme). WQ : aire, poids, puis pour u et pour v les sommes g g', g d, d d, g, d (g : pente de l'image, sans unite ; d en mm)
    const int F_ = 30; static bool Image; static int nw; static int[] WT, WS, WC; static double[] WQ, WL; static float[] WU;
    static void Fiche(int v, int cas, float u0, float v0, double lam, double aire, double poids, double[] g)
    {
        int w = WT[v]; while (w >= 0 && !(WC[w] == cas && Math.Abs(WU[2 * w] - u0) + Math.Abs(WU[2 * w + 1] - v0) < 3e-5f)) w = WS[w];
        if (w < 0) { if (nw == WC.Length) { Array.Resize(ref WC, 2 * nw); Array.Resize(ref WS, 2 * nw); Array.Resize(ref WL, 2 * nw); Array.Resize(ref WU, 4 * nw); Array.Resize(ref WQ, 2 * F_ * nw); } w = nw++; WC[w] = cas; WU[2 * w] = u0; WU[2 * w + 1] = v0; WL[w] = lam; WS[w] = WT[v]; WT[v] = w; }
        int q = F_ * w; WQ[q] += aire; WQ[q + 1] += poids;
        for (int k = 0; k < 2; k++) { double a = g[4 * k], b = g[4 * k + 1], c = g[4 * k + 2], d = g[4 * k + 3]; int j = q + 2 + 14 * k; WQ[j] += poids * a * a; WQ[j + 1] += poids * a * b; WQ[j + 2] += poids * a * c; WQ[j + 3] += poids * b * b; WQ[j + 4] += poids * b * c; WQ[j + 5] += poids * c * c; WQ[j + 6] += poids * a * d; WQ[j + 7] += poids * b * d; WQ[j + 8] += poids * c * d; WQ[j + 9] += poids * d * d; WQ[j + 10] += poids * a; WQ[j + 11] += poids * b; WQ[j + 12] += poids * c; WQ[j + 13] += poids * d; }
    }
    static double Somme(int w, int k, double x, double y, double z) { int j = F_ * w + 12 + 14 * k; return WQ[j] * x + WQ[j + 1] * y + WQ[j + 2] * z + WQ[j + 3]; }      // somme ponderee des images predites au point
    static double Carre(int w, int k, double x, double y, double z) { int j = F_ * w + 2 + 14 * k; return x * (WQ[j] * x + 2 * (WQ[j + 1] * y + WQ[j + 2] * z + WQ[j + 6])) + y * (WQ[j + 3] * y + 2 * (WQ[j + 4] * z + WQ[j + 7])) + z * (WQ[j + 5] * z + 2 * WQ[j + 8]) + WQ[j + 9]; }
    static double Ecart_(int w, double x, double y, double z, double mu, double mv) { double su = Somme(w, 0, x, y, z), sv = Somme(w, 1, x, y, z), p = WQ[F_ * w + 1]; return WL[w] * Math.Max(0, Carre(w, 0, x, y, z) - 2 * mu * su + mu * mu * p + Carre(w, 1, x, y, z) - 2 * mv * sv + mv * mv * p) / Math.Max(WQ[F_ * w], 1e-9); }
    static double Glisse(int a, int b, double x, double y, double z, bool fond)
    {
        double r = 0, dx = X[3 * a] - X[3 * b], dy = X[3 * a + 1] - X[3 * b + 1], dz = X[3 * a + 2] - X[3 * b + 2], loin = 4 * (dx * dx + dy * dy + dz * dz) + 1; int suite;
        for (int i = WT[a]; i >= 0; i = suite)
        {
            suite = WS[i]; double pi = WQ[F_ * i + 1], ui = Somme(i, 0, x, y, z), vi = Somme(i, 1, x, y, z), mieux = loin, ub = 0, vb = 0; int j = -1; ui /= pi; vi /= pi;
            for (int k = WT[b]; k >= 0; k = WS[k]) if (WC[k] == WC[i]) { double pk = WQ[F_ * k + 1], uk = Somme(k, 0, x, y, z) / pk, vk = Somme(k, 1, x, y, z) / pk, d = (ui - uk) * (ui - uk) + (vi - vk) * (vi - vk); if (d < mieux) { mieux = d; j = k; ub = uk; vb = vk; } }
            if (fond) { if (j < 0) { WS[i] = WT[b]; WT[b] = i; } else for (int k = 0; k < F_; k++) WQ[F_ * j + k] += WQ[F_ * i + k]; continue; }
            if (j < 0) r = Math.Max(r, Ecart_(i, x, y, z, ui, vi)); else { double pj = WQ[F_ * j + 1], mu = (pi * ui + pj * ub) / (pi + pj), mv = (pi * vi + pj * vb) / (pi + pj); r = Math.Max(r, Math.Max(Ecart_(i, x, y, z, mu, mv), Ecart_(j, x, y, z, mu, mv))); }
        }
        if (fond) WT[a] = -1; else for (int k = WT[b]; k >= 0; k = WS[k]) { double p = WQ[F_ * k + 1]; r = Math.Max(r, Ecart_(k, x, y, z, Somme(k, 0, x, y, z) / p, Somme(k, 1, x, y, z) / p)); }
        return r;
    }

    static void Candidate(int a, int b)
    {
        int p = 10 * a, q = 10 * b; double ax = X[3 * a], ay = X[3 * a + 1], az = X[3 * a + 2], bx = X[3 * b], by = X[3 * b + 1], bz = X[3 * b + 2], mx = .5 * (ax + bx), my = .5 * (ay + by), mz = .5 * (az + bz), l2 = (ax - bx) * (ax - bx) + (ay - by) * (ay - by) + (az - bz) * (az - bz), r = 1e-4 * (S[a] + S[b]);
        double A = Q[p] + Q[q] + r, B = Q[p + 1] + Q[q + 1], C = Q[p + 2] + Q[q + 2], D = Q[p + 4] + Q[q + 4] + r, E = Q[p + 5] + Q[q + 5], F = Q[p + 7] + Q[q + 7] + r, gx = r * mx - Q[p + 3] - Q[q + 3], gy = r * my - Q[p + 6] - Q[q + 6], gz = r * mz - Q[p + 8] - Q[q + 8];
        double c0 = D * F - E * E, c1 = C * E - B * F, c2 = B * E - C * D, de = A * c0 + B * c1 + C * c2; Pas s = new Pas(); s.a = a; s.b = b; s.va = Ver[a]; s.vb = Ver[b]; s.c = 1e30;
        if (de > 1e-14 * A * D * F)
        {
            double x = (c0 * gx + c1 * gy + c2 * gz) / de, y = (c1 * gx + (A * F - C * C) * gy + (B * C - A * E) * gz) / de, z = (c2 * gx + (B * C - A * E) * gy + (A * D - B * B) * gz) / de, d2 = (x - mx) * (x - mx) + (y - my) * (y - my) + (z - mz) * (z - mz);
            if (d2 < l2) { s.c = Cout(a, b, x, y, z); s.x = x; s.y = y; s.z = z; }
        }
        double c = Cout(a, b, ax, ay, az); if (c < s.c - 1e-12) { s.c = c; s.x = ax; s.y = ay; s.z = az; } c = Cout(a, b, bx, by, bz); if (c < s.c - 1e-12) { s.c = c; s.x = bx; s.y = by; s.z = bz; } c = Cout(a, b, mx, my, mz); if (c < s.c - 1e-12) { s.c = c; s.x = mx; s.y = my; s.z = mz; }
        s.c += NU * NU * l2; if (s.c <= Plafond) Pousse(s);
    }

    static bool Permis(Pas s)
    {
        // meme topologie : les voisins communs sont exactement les troisiemes sommets des triangles de l'arete
        int a = s.a, b = s.b, m = ++tour, commun = 0, tiers = 0, n = 0; tour += 3;
        for (int c = Tete[a]; c >= 0; c = Suite[c]) { int t = c / 3; if (Mort[t]) continue; for (int k = 0; k < 3; k++) { int v = V[3 * t + k]; if (v != a && v != b && Marque[v] < m) Marque[v] = m; } }
        for (int c = Tete[b]; c >= 0; c = Suite[c]) { int t = c / 3; if (Mort[t]) continue; for (int k = 0; k < 3; k++) { int v = V[3 * t + k]; if (v != a && v != b && Marque[v] == m) { Marque[v] = m + 1; commun++; } } }
        for (int c = Tete[a]; c >= 0; c = Suite[c]) { int t = c / 3; if (Mort[t]) continue; int i = V[3 * t], j = V[3 * t + 1], k = V[3 * t + 2]; if (i != b && j != b && k != b) continue; n++; int v = i != a && i != b ? i : j != a && j != b ? j : k; if (Marque[v] == m + 1) { Marque[v] = m + 2; tiers++; } }
        if (n == 0 || (!Fondre && (commun != tiers || (n > 1 && Libre[a] && Libre[b])))) return false;
        // aucun triangle ne se retourne ni ne devient une aiguille
        for (int cote = 0; cote < 2; cote++)
        {
            int v = cote == 0 ? a : b, o = cote == 0 ? b : a;
            for (int c = Tete[v]; c >= 0; c = Suite[c])
            {
                int t = c / 3; if (Mort[t]) continue; int i = V[c], j = V[c % 3 == 2 ? c - 2 : c + 1], k = V[c % 3 == 0 ? c + 2 : c - 1]; if (j == o || k == o) continue;
                double jx = X[3 * j], jy = X[3 * j + 1], jz = X[3 * j + 2], ux = X[3 * k] - jx, uy = X[3 * k + 1] - jy, uz = X[3 * k + 2] - jz, px = X[3 * i] - jx, py = X[3 * i + 1] - jy, pz = X[3 * i + 2] - jz, qx = s.x - jx, qy = s.y - jy, qz = s.z - jz;
                double ox = uy * pz - uz * py, oy = uz * px - ux * pz, oz = ux * py - uy * px, nx = uy * qz - uz * qy, ny = uz * qx - ux * qz, nz = ux * qy - uy * qx, lo = Math.Sqrt(ox * ox + oy * oy + oz * oz), ln = Math.Sqrt(nx * nx + ny * ny + nz * nz);
                if (ln < 1e-9 || nx * ox + ny * oy + nz * oz < .35 * ln * lo || nx * G[3 * t] + ny * G[3 * t + 1] + nz * G[3 * t + 2] < .15 * ln) return false;
                double u2 = ux * ux + uy * uy + uz * uz, fo = lo / (u2 + px * px + py * py + pz * pz + (px - ux) * (px - ux) + (py - uy) * (py - uy) + (pz - uz) * (pz - uz)), fn = ln / (u2 + qx * qx + qy * qy + qz * qz + (qx - ux) * (qx - ux) + (qy - uy) * (qy - uy) + (qz - uz) * (qz - uz)); if (fn < .012 && fn < .7 * fo) return false;      // forme : 0,29 pour un triangle equilateral
            }
        }
        return true;
    }

    static void Fond(Pas s)
    {
        int a = s.a, b = s.b, dernier = -1; if (Image) Glisse(a, b, s.x, s.y, s.z, true); X[3 * b] = s.x; X[3 * b + 1] = s.y; X[3 * b + 2] = s.z; for (int k = 0; k < 10; k++) Q[10 * b + k] += Q[10 * a + k]; S[b] += S[a]; Libre[b] |= Libre[a]; Ver[a]++; Ver[b]++;
        for (int c = Tete[a]; c >= 0; c = Suite[c]) { int t = c / 3; if (!Mort[t]) { if (V[3 * t] == b || V[3 * t + 1] == b || V[3 * t + 2] == b) { Mort[t] = true; vifs--; } else V[c] = b; } dernier = c; }
        if (dernier >= 0) { Suite[dernier] = Tete[b]; Tete[b] = Tete[a]; } Tete[a] = -1;
        int p = -1; for (int c = Tete[b]; c >= 0; c = Suite[c]) { if (Mort[c / 3]) { if (p < 0) Tete[b] = Suite[c]; else Suite[p] = Suite[c]; } else p = c; }
        if (Fondre)                                                                  // deux triangles devenus le meme : un seul reste
        {
            for (int c = Tete[b]; c >= 0; c = Suite[c]) { int t = c / 3; if (Mort[t]) continue; int u1 = V[c % 3 == 2 ? c - 2 : c + 1], u2 = V[c % 3 == 0 ? c + 2 : c - 1]; for (int d = Suite[c]; d >= 0; d = Suite[d]) { int t2 = d / 3; if (!Mort[t2] && V[d % 3 == 2 ? d - 2 : d + 1] == u1 && V[d % 3 == 0 ? d + 2 : d - 1] == u2) { Mort[t2] = true; vifs--; } } }
        }
        int m = ++tour; for (int c = Tete[b]; c >= 0; c = Suite[c]) { int t = c / 3; if (Mort[t]) continue; for (int k = 0; k < 3; k++) { int v = V[3 * t + k]; if (v != b && Marque[v] != m) { Marque[v] = m; Candidate(b, v); } } }
    }

    // l'image saute-t-elle d'un triangle a l'autre au sommet s ? (tube deroule : la meme case se retrouve bord a bord)
    static bool Saute(float[] U, int t1, int t2, int s) { int i = V[3 * t1] == s ? 0 : V[3 * t1 + 1] == s ? 1 : 2, j = V[3 * t2] == s ? 0 : V[3 * t2 + 1] == s ? 1 : 2; return Math.Abs(U[6 * t1 + 2 * i] - U[6 * t2 + 2 * j]) + Math.Abs(U[6 * t1 + 2 * i + 1] - U[6 * t2 + 2 * j + 1]) > 3e-5f; }

    static double Echelle(float[] U, int r) { double e1 = U[6 * r + 2] - U[6 * r], e2 = U[6 * r + 3] - U[6 * r + 1], e3 = U[6 * r + 4] - U[6 * r], e4 = U[6 * r + 5] - U[6 * r + 1]; return Math.Sqrt(.5 * Math.Abs(e1 * e4 - e2 * e3) / Math.Max(Aire[r], 1e-9)); }      // unites d'image par mm
    static double Opt(string[] a, string cle, double d) { foreach (string s in a) if (s.StartsWith(cle + "=")) return double.Parse(s.Substring(cle.Length + 1), CultureInfo.InvariantCulture); return d; }

    // points -> triangle le plus proche dans la case voulue (-1 : partout). entree : int32 triangles, points ; float32 9 par triangle (mm) ; int32 case de chaque triangle ; float32 6 par point (place, normale) ; int32 case voulue. sortie : int32 triangle, float32 trois poids, float32 distance
    static void Proches(string[] a)
    {
        byte[] z = File.ReadAllBytes(a[1]); int nt = BitConverter.ToInt32(z, 0), np = BitConverter.ToInt32(z, 4), o = 8; float[] A = new float[9 * nt], P = new float[6 * np]; int[] K = new int[nt], C = new int[np]; Buffer.BlockCopy(z, o, A, 0, 36 * nt); o += 36 * nt; Buffer.BlockCopy(z, o, K, 0, 4 * nt); o += 4 * nt; Buffer.BlockCopy(z, o, P, 0, 24 * np); o += 24 * np; Buffer.BlockCopy(z, o, C, 0, 4 * np);
        double kk = Opt(a, "normale", 50); kk *= kk; double[] X_ = new double[9 * nt], ai = new double[nt]; int[] T_ = new int[3 * nt]; for (int i = 0; i < 9 * nt; i++) X_[i] = A[i]; for (int i = 0; i < 3 * nt; i++) T_[i] = i; double[] G_ = Outils.Normales(X_, T_, nt, ai);
        Dictionary<int, List<int>> par = new Dictionary<int, List<int>>(); foreach (int c in C) if (!par.ContainsKey(c)) par[c] = new List<int>();
        for (int i = 0; i < nt; i++) if (ai[i] > 1e-7) { List<int> l; if (par.TryGetValue(-1, out l)) l.Add(i); if (par.TryGetValue(K[i], out l)) l.Add(i); }
        Dictionary<int, Arbre> arb = new Dictionary<int, Arbre>(); foreach (KeyValuePair<int, List<int>> e in par) if (e.Value.Count > 0) arb[e.Key] = new Arbre(X_, T_, G_, e.Value.ToArray());
        int[] R = new int[np]; float[] W = new float[4 * np]; ParallelOptions po = new ParallelOptions(); po.MaxDegreeOfParallelism = (int)Opt(a, "fils", 6);
        Parallel.For(0, (np + 63) / 64, po, delegate(int b) { int[] pile = new int[256]; double[] w = new double[3]; double d2; for (int i = 64 * b; i < Math.Min(np, 64 * b + 64); i++) { Arbre q; R[i] = -1; if (!arb.TryGetValue(C[i], out q)) continue; R[i] = q.Proche(P[6 * i], P[6 * i + 1], P[6 * i + 2], P[6 * i + 3], P[6 * i + 4], P[6 * i + 5], kk, pile, w, out d2); for (int k = 0; k < 3; k++) W[4 * i + k] = (float)w[k]; W[4 * i + 3] = (float)Math.Sqrt(d2); } });
        byte[] s = new byte[20 * np]; Buffer.BlockCopy(R, 0, s, 0, 4 * np); Buffer.BlockCopy(W, 0, s, 4 * np, 16 * np); File.WriteAllBytes(a[2], s);
    }

    static void Main(string[] a)
    {
        if (a[0] == "ecart") { Ecart(a); return; }
        if (a[0] == "proches") { Proches(a); return; }
        Stopwatch h = Stopwatch.StartNew(); byte[] z = File.ReadAllBytes(a[1]); nV = BitConverter.ToInt32(z, 0); nT = BitConverter.ToInt32(z, 4); int o = 8; X = new double[3 * nV]; Buffer.BlockCopy(z, o, X, 0, 24 * nV); o += 24 * nV; T = new int[3 * nT]; Buffer.BlockCopy(z, o, T, 0, 12 * nT); o += 12 * nT;
        float[] N = new float[9 * nT], U = new float[6 * nT], E = new float[nT], CO = new float[nT], BO = new float[3 * nT]; int[] K = new int[nT]; Buffer.BlockCopy(z, o, N, 0, 36 * nT); o += 36 * nT; Buffer.BlockCopy(z, o, U, 0, 24 * nT); o += 24 * nT; Buffer.BlockCopy(z, o, K, 0, 4 * nT); o += 4 * nT; Buffer.BlockCopy(z, o, E, 0, 4 * nT); o += 4 * nT; Buffer.BlockCopy(z, o, CO, 0, 4 * nT); o += 4 * nT; Buffer.BlockCopy(z, o, BO, 0, 12 * nT); z = null;
        int cible = (int)Opt(a, "cible", 0); double ecart = Opt(a, "ecart", 1e9), bord = Opt(a, "bord", 10), couture = Opt(a, "couture", 1), image = Opt(a, "image", .3), pli = Math.Cos(Opt(a, "pli", 30) * Math.PI / 180), kk = Opt(a, "normale", 6); kk *= kk; Fondre = Opt(a, "libre", 0) > 0; ParallelOptions po = new ParallelOptions(); po.MaxDegreeOfParallelism = (int)Opt(a, "fils", 4);
        double[] mi = new double[3]; for (int i = 0; i < nV; i++) for (int k = 0; k < 3; k++) mi[k] += X[3 * i + k] / nV; for (int i = 0; i < nV; i++) for (int k = 0; k < 3; k++) X[3 * i + k] = (X[3 * i + k] - mi[k]) * 1000;      // millimetres, autour du milieu
        double[] X0 = (double[])X.Clone(); Aire = new double[nT]; G = Outils.Normales(X, T, nT, Aire); V = (int[])T.Clone(); Q = new double[10 * nV]; S = new double[nV]; Tete = new int[nV]; Suite = new int[3 * nT]; Ver = new int[nV]; Marque = new int[nV]; Mort = new bool[nT]; Libre = new bool[nV]; for (int i = 0; i < nV; i++) Tete[i] = -1;
        for (int t = 0; t < nT; t++) { if (Aire[t] < 1e-7 || V[3 * t] == V[3 * t + 1] || V[3 * t + 1] == V[3 * t + 2] || V[3 * t] == V[3 * t + 2]) { Mort[t] = true; continue; } vifs++; for (int c = 3 * t; c < 3 * t + 3; c++) { Suite[c] = Tete[V[c]]; Tete[V[c]] = c; } }
        int depart = vifs; long[] cle = new long[3 * vifs]; int[] coin = new int[3 * vifs]; int m = 0;
        for (int t = 0; t < nT; t++)
        {
            if (Mort[t]) continue; double x = G[3 * t], y = G[3 * t + 1], w = G[3 * t + 2], d = -(x * X[3 * V[3 * t]] + y * X[3 * V[3 * t] + 1] + w * X[3 * V[3 * t] + 2]);
            for (int k = 0; k < 3; k++) { int v = V[3 * t + k]; Plan(v, x, y, w, d, Aire[t] * E[t]); S[v] += Aire[t]; int u = V[3 * t + (k + 1) % 3]; cle[m] = ((long)Math.Min(u, v) << 32) | (uint)Math.Max(u, v); coin[m++] = 3 * t + k; }
        }
        Array.Sort(cle, coin); int nb = 0, nc = 0, nl = 0, nm = 0;
        for (int i = 0; i < m; )
        {
            int j = i; while (j < m && cle[j] == cle[i]) j++; int u = (int)(cle[i] >> 32), v = (int)(cle[i] & 0xffffffff), n = j - i; double ex = X[3 * v] - X[3 * u], ey = X[3 * v + 1] - X[3 * u + 1], ez = X[3 * v + 2] - X[3 * u + 2], l2 = ex * ex + ey * ey + ez * ez, poids = 0; int t1 = coin[i] / 3, t2 = coin[Math.Min(i + 1, j - 1)] / 3; double cs = G[3 * t1] * G[3 * t2] + G[3 * t1 + 1] * G[3 * t2 + 1] + G[3 * t1 + 2] * G[3 * t2 + 2];
            if (n == 1) { poids = bord * BO[coin[i]]; nb++; Libre[u] = Libre[v] = true; } else if (n > 2) { poids = bord; nm++; } else if (cs < -.5) { poids = bord; nl++; } else if (K[t1] != K[t2] || Saute(U, t1, t2, u) || Saute(U, t1, t2, v)) { poids = couture * Math.Max(CO[t1], CO[t2]); nc++; }
            if (poids > 0) for (int q = i; q < j; q++) { int t = coin[q] / 3; double x = ey * G[3 * t + 2] - ez * G[3 * t + 1], y = ez * G[3 * t] - ex * G[3 * t + 2], w = ex * G[3 * t + 1] - ey * G[3 * t], l = Math.Sqrt(x * x + y * y + w * w); if (l < 1e-12) continue; x /= l; y /= l; w /= l; double d = -(x * X[3 * u] + y * X[3 * u + 1] + w * X[3 * u + 2]); Plan(u, x, y, w, d, poids * l2 * E[t]); Plan(v, x, y, w, d, poids * l2 * E[t]); }
            i = j;
        }
        // echelle de chaque ilot (mm de tole par unite d'image), puis pente de l'image dans chaque triangle
        Image = image > 0;
        if (Image)
        {
            Dictionary<int, double[]> ech = new Dictionary<int, double[]>(); for (int t = 0; t < nT; t++) if (!Mort[t]) { double[] e; if (!ech.TryGetValue(K[t], out e)) { e = new double[2]; ech[K[t]] = e; } e[0] += Aire[t]; e[1] += .5 * Math.Abs((double)(U[6 * t + 2] - U[6 * t]) * (U[6 * t + 5] - U[6 * t + 1]) - (double)(U[6 * t + 3] - U[6 * t + 1]) * (U[6 * t + 4] - U[6 * t])); }
            WT = new int[nV]; for (int i = 0; i < nV; i++) WT[i] = -1; int cap = nV + nV / 2 + 16; WS = new int[cap]; WC = new int[cap]; WL = new double[cap]; WU = new float[2 * cap]; WQ = new double[F_ * cap]; double[] g = new double[8];
            for (int t = 0; t < nT; t++)
            {
                if (Mort[t]) continue; double[] e = ech[K[t]]; if (e[1] < 1e-14) continue; double mm = Math.Sqrt(e[0] / e[1]), pente = 0; int i = 3 * V[3 * t], j = 3 * V[3 * t + 1], k = 3 * V[3 * t + 2];
                double ax = X[j] - X[i], ay = X[j + 1] - X[i + 1], az = X[j + 2] - X[i + 2], bx = X[k] - X[i], by = X[k + 1] - X[i + 1], bz = X[k + 2] - X[i + 2], aa = ax * ax + ay * ay + az * az, ab = ax * bx + ay * by + az * bz, bb = bx * bx + by * by + bz * bz, de = aa * bb - ab * ab; if (de < 1e-12) continue;
                for (int q = 0; q < 2; q++) { double d1 = mm * (U[6 * t + 2 + q] - U[6 * t + q]), d2 = mm * (U[6 * t + 4 + q] - U[6 * t + q]), p1 = (d1 * bb - d2 * ab) / de, p2 = (d2 * aa - d1 * ab) / de; g[4 * q] = p1 * ax + p2 * bx; g[4 * q + 1] = p1 * ay + p2 * by; g[4 * q + 2] = p1 * az + p2 * bz; g[4 * q + 3] = mm * U[6 * t + q] - g[4 * q] * X[i] - g[4 * q + 1] * X[i + 1] - g[4 * q + 2] * X[i + 2]; pente += g[4 * q] * g[4 * q] + g[4 * q + 1] * g[4 * q + 1] + g[4 * q + 2] * g[4 * q + 2]; }
                double poids = Aire[t] * E[t] * Math.Min(1, 16 / Math.Max(pente, 1e-9)), lam = image * image * CO[t]; for (int c = 0; c < 3; c++) Fiche(V[3 * t + c], K[t], U[6 * t + 2 * c], U[6 * t + 2 * c + 1], lam, Aire[t], Math.Max(poids, 1e-9), g);
            }
        }
        double atteint = 0, limite = ecart * ecart; int refus = 0, passes = 0;
        // seuils qui montent d'un tiers a chaque fois : une arete refusee est reessayee, voisinage change, avant d'en payer de plus cheres
        for (double seuil = 1e-4; vifs > cible; seuil *= 1.8)
        {
            double haut = Math.Min(seuil, limite);
            for (int passe = 0; passe < 5 && vifs > cible; passe++)
            {
                nh = 0; passes++; int avant = vifs; long der = -1; if (passes > 1) { m = 0; for (int t = 0; t < nT; t++) if (!Mort[t]) for (int k = 0; k < 3; k++) { int u = V[3 * t + k], v = V[3 * t + (k + 1) % 3]; cle[m++] = ((long)Math.Min(u, v) << 32) | (uint)Math.Max(u, v); } Array.Sort(cle, 0, m); }
                Plafond = haut; for (int i = 0; i < m; i++) if (cle[i] != der) { der = cle[i]; Candidate((int)(der >> 32), (int)(der & 0xffffffff)); }
                while (vifs > cible && nh > 0) { Pas s = Tire(); if (Ver[s.a] != s.va || Ver[s.b] != s.vb || Tete[s.a] < 0 || Tete[s.b] < 0) continue; if (!Permis(s)) { refus++; continue; } atteint = Math.Max(atteint, s.c); Fond(s); }
                if (avant - vifs < avant / 100 + 1) break;
            }
            if (seuil >= limite || seuil > 1e9) break;
        }
        double t0 = h.Elapsed.TotalSeconds;

        // ---- triangles gardes, puis normale et image relues sur la surface d'origine, dans la meme case
        int[] F = new int[vifs]; m = 0; for (int t = 0; t < nT; t++) if (!Mort[t]) F[m++] = t;
        Dictionary<int, int> rang = new Dictionary<int, int>(); List<int>[] parcase = new List<int>[0]; List<List<int>> cs_ = new List<List<int>>(); int[] ca = new int[nT]; for (int t = 0; t < nT; t++) { int r; if (!rang.TryGetValue(K[t], out r)) { r = cs_.Count; rang[K[t]] = r; cs_.Add(new List<int>()); } ca[t] = r; if (Aire[t] >= 1e-7) cs_[r].Add(t); } parcase = cs_.ToArray();
        Arbre[] arbres = new Arbre[parcase.Length]; bool[] utile = new bool[parcase.Length]; foreach (int t in F) utile[ca[t]] = true; Parallel.For(0, arbres.Length, po, delegate(int i) { if (utile[i]) arbres[i] = new Arbre(X0, T, G, parcase[i].ToArray()); });
        double[] NC = new double[9 * vifs], UC = new double[6 * vifs], DC = new double[3 * vifs], RC = new double[3 * vifs], GN = new double[3 * vifs];      // par coin : normale et image d'origine, carre de la distance, unites d'image par mm
         double tol = Math.Max(.05, Math.Sqrt(atteint));
        Parallel.For(0, (vifs + 255) / 256, po, delegate(int bloc)
        {
            int[] pile = new int[256]; double[] w = new double[3]; double d2;
            for (int f = 256 * bloc; f < Math.Min(vifs, 256 * bloc + 256); f++)
            {
                int t = F[f]; double x, y, q; Outils.Normale(X, V[3 * t], V[3 * t + 1], V[3 * t + 2], out x, out y, out q); GN[3 * f] = x; GN[3 * f + 1] = y; GN[3 * f + 2] = q; double[] c = new double[3]; for (int k = 0; k < 3; k++) for (int j = 0; j < 3; j++) c[k] += X[3 * V[3 * t + j] + k] / 3;
                int rm = arbres[ca[t]].Proche(c[0], c[1], c[2], x, y, q, kk, pile, w, out d2); double um = w[0] * U[6 * rm] + w[1] * U[6 * rm + 2] + w[2] * U[6 * rm + 4], vm = w[0] * U[6 * rm + 1] + w[1] * U[6 * rm + 3] + w[2] * U[6 * rm + 5], em = Echelle(U, rm);      // image au milieu du triangle : les trois coins doivent en etre a la bonne distance
                for (int k = 0; k < 3; k++)
                {
                    int v = 3 * V[3 * t + k], r = -1; double dx = c[0] - X[v], dy = c[1] - X[v + 1], dz = c[2] - X[v + 2], l = Math.Sqrt(dx * dx + dy * dy + dz * dz), s = Math.Min(.12, .6 * tol / Math.Max(l, 1e-9)), pire = 1e30;      // un peu vers le milieu : du bon cote d'une arete nette ou d'une couture
                    for (int essai = 0; essai < 5; essai++, s = Math.Min(.9, Math.Max(3 * s, .1)))
                    {
                        int r_ = arbres[ca[t]].Proche(X[v] + s * dx, X[v + 1] + s * dy, X[v + 2] + s * dz, x, y, q, kk, pile, w, out d2); double a1, b1, c1; Outils.Point(X0, T, r_, X[v], X[v + 1], X[v + 2], out a1, out b1, out c1); double du = a1 * U[6 * r_] + b1 * U[6 * r_ + 2] + c1 * U[6 * r_ + 4] - um, dv = a1 * U[6 * r_ + 1] + b1 * U[6 * r_ + 3] + c1 * U[6 * r_ + 5] - vm, faux = Math.Sqrt(du * du + dv * dv) - 2.5 * Math.Max(em, Echelle(U, r_)) * (l + 3 * tol);
                        if (faux < pire) { pire = faux; r = r_; } if (faux <= 0) { r = r_; break; }
                    }
                    double wa, wb, wc; DC[3 * f + k] = Outils.Point(X0, T, r, X[v], X[v + 1], X[v + 2], out wa, out wb, out wc); RC[3 * f + k] = Echelle(U, r);
                    double nx = 0, ny = 0, nz = 0; for (int j = 0; j < 3; j++) { double p = j == 0 ? wa : j == 1 ? wb : wc; UC[6 * f + 2 * k] += p * U[6 * r + 2 * j]; UC[6 * f + 2 * k + 1] += p * U[6 * r + 2 * j + 1]; nx += p * N[9 * r + 3 * j]; ny += p * N[9 * r + 3 * j + 1]; nz += p * N[9 * r + 3 * j + 2]; } l = Math.Sqrt(nx * nx + ny * ny + nz * nz); if (l < 1e-6) { nx = x; ny = y; nz = q; l = 1; } NC[9 * f + 3 * k] = nx / l; NC[9 * f + 3 * k + 1] = ny / l; NC[9 * f + 3 * k + 2] = nz / l;
                }
            }
        });
        // coins d'un meme sommet et d'une meme case dont les normales se suivent : un seul sommet
        long[] cc = new long[3 * vifs]; int[] co = new int[3 * vifs]; for (int f = 0; f < vifs; f++) for (int k = 0; k < 3; k++) { cc[3 * f + k] = ((long)V[3 * F[f] + k] << 32) | (uint)ca[F[f]]; co[3 * f + k] = 3 * f + k; } Array.Sort(cc, co);
        List<int> deb = new List<int>(); for (int i = 0; i < cc.Length; i++) if (i == 0 || cc[i] != cc[i - 1]) deb.Add(i); deb.Add(cc.Length); int ng = deb.Count - 1; int[] idx = new int[3 * vifs]; List<float[]>[] sortie = new List<float[]>[ng]; double[] SG = new double[3 * vifs];
        Parallel.For(0, (ng + 255) / 256, po, delegate(int bloc)
        {
            for (int g = 256 * bloc; g < Math.Min(ng, 256 * bloc + 256); g++)
            {
                int d = deb[g], n = deb[g + 1] - d; int[] l = new int[n]; for (int i = 0; i < n; i++) l[i] = i; bool bouge = true;
                while (bouge) { bouge = false; for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) if (l[j] < l[i]) { int p = 3 * co[d + i], q = 3 * co[d + j]; if (NC[p] * NC[q] + NC[p + 1] * NC[q + 1] + NC[p + 2] * NC[q + 2] > pli && Math.Abs(UC[2 * co[d + i]] - UC[2 * co[d + j]]) + Math.Abs(UC[2 * co[d + i] + 1] - UC[2 * co[d + j] + 1]) <= Math.Max(RC[co[d + i]], RC[co[d + j]]) * (2 * tol + .3) + 1e-6) { l[i] = l[j]; bouge = true; } } }
                sortie[g] = new List<float[]>(); int v = 3 * (int)(cc[d] >> 32);
                for (int e = 0; e < n; e++)
                {
                    if (l[e] != e) continue; double nx = 0, ny = 0, nz = 0, pres = 1e30; float u0 = 0, v0 = 0;      // image : celle du coin dont la surface d'origine passe le plus pres du sommet
                    for (int i = 0; i < n; i++) if (l[i] == e)
                    {
                        int c = co[d + i], f = c / 3, k = c % 3, t = F[f]; int p = 3 * V[3 * t + (k + 1) % 3], q = 3 * V[3 * t + (k + 2) % 3]; double ux = X[p] - X[v], uy = X[p + 1] - X[v + 1], uz = X[p + 2] - X[v + 2], vx = X[q] - X[v], vy = X[q + 1] - X[v + 1], vz = X[q + 2] - X[v + 2], ag = Math.Acos(Math.Max(-1, Math.Min(1, (ux * vx + uy * vy + uz * vz) / Math.Max(1e-12, Math.Sqrt((ux * ux + uy * uy + uz * uz) * (vx * vx + vy * vy + vz * vz)))))) + 1e-3;
                        nx += ag * NC[3 * c]; ny += ag * NC[3 * c + 1]; nz += ag * NC[3 * c + 2]; if (DC[c] < pres) { pres = DC[c]; u0 = (float)UC[2 * c]; v0 = (float)UC[2 * c + 1]; }
                    }
                    double ln = Math.Max(1e-12, Math.Sqrt(nx * nx + ny * ny + nz * nz)); nx /= ln; ny /= ln; nz /= ln;
                    int place = sortie[g].Count; sortie[g].Add(new float[] { (float)nx, (float)ny, (float)nz, u0, v0 });
                    for (int i = 0; i < n; i++) if (l[i] == e)
                    {
                        int c = co[d + i], f = c / 3; idx[c] = place; if (nx * GN[3 * f] + ny * GN[3 * f + 1] + nz * GN[3 * f + 2] < .2) { idx[c] = sortie[g].Count; sortie[g].Add(new float[] { (float)GN[3 * f], (float)GN[3 * f + 1], (float)GN[3 * f + 2], u0, v0 }); }      // coin tourne de plus de 78 degres : la normale de sa face
                    }
                }
            }
        });
        int total = 0; int[] baseg = new int[ng]; for (int g = 0; g < ng; g++) { baseg[g] = total; total += sortie[g].Count; } float[] OP = new float[3 * total], ON = new float[3 * total], OU = new float[2 * total], GL = new float[vifs]; int[] OT = new int[3 * vifs];
        for (int g = 0; g < ng; g++) { int v = 3 * (int)(cc[deb[g]] >> 32); for (int i = deb[g]; i < deb[g + 1]; i++) OT[co[i]] = baseg[g] + idx[co[i]]; for (int i = 0; i < sortie[g].Count; i++) { int n = baseg[g] + i; float[] s = sortie[g][i]; for (int k = 0; k < 3; k++) { OP[3 * n + k] = (float)(X[v + k] / 1000 + mi[k]); ON[3 * n + k] = s[k]; } OU[2 * n] = s[3]; OU[2 * n + 1] = s[4]; } }
        // glissement de l'image : au milieu du triangle et de ses aretes, image tendue contre image relue
        Parallel.For(0, (vifs + 255) / 256, po, delegate(int bloc)
        {
            int[] pile = new int[256]; double[] w = new double[3]; double d2; double[,] M = { { 1 / 3.0, 1 / 3.0, 1 / 3.0 }, { .5, .5, 0 }, { 0, .5, .5 }, { .5, 0, .5 } };
            for (int f = 256 * bloc; f < Math.Min(vifs, 256 * bloc + 256); f++) for (int q = 0; q < 4; q++)
            {
                int t = F[f]; double x = 0, y = 0, s = 0, u = 0, v = 0; for (int k = 0; k < 3; k++) { double p = .94 * M[q, k] + .02; int i = 3 * V[3 * t + k], j = 2 * OT[3 * f + k]; x += p * X[i]; y += p * X[i + 1]; s += p * X[i + 2]; u += p * OU[j]; v += p * OU[j + 1]; }
                int r = arbres[ca[t]].Proche(x, y, s, GN[3 * f], GN[3 * f + 1], GN[3 * f + 2], kk, pile, w, out d2); double u1 = 0, v1 = 0; for (int k = 0; k < 3; k++) { u1 += w[k] * U[6 * r + 2 * k]; v1 += w[k] * U[6 * r + 2 * k + 1]; } double ech = Echelle(U, r); GL[f] = Math.Max(GL[f], (float)(Math.Sqrt((u - u1) * (u - u1) + (v - v1) * (v - v1)) / Math.Max(ech, 1e-9)));
            }
        });
        using (BinaryWriter b = new BinaryWriter(File.Create(a[2]))) { b.Write(total); b.Write(vifs); Ecrit(b, OP, 12 * total); Ecrit(b, ON, 12 * total); Ecrit(b, OU, 8 * total); Ecrit(b, OT, 12 * vifs); Ecrit(b, F, 4 * vifs); Ecrit(b, GL, 4 * vifs); b.Write((float)Math.Sqrt(atteint)); }
        Console.WriteLine(string.Format(CultureInfo.InvariantCulture, "{0} triangles -> {1}, {2} sommets ({3:F2} par triangle), ecart moyen au pire {4:F3} mm ; aretes : {5} bords, {6} coutures, {7} en lame, {8} multiples ; {9} refus, {12} passes ; {10:F1} s puis {11:F1} s", depart, vifs, total, (double)total / Math.Max(1, vifs), Math.Sqrt(atteint), nb, nc, nl, nm, refus, t0, h.Elapsed.TotalSeconds - t0, passes));
    }
    static void Ecrit(BinaryWriter b, Array t, int n) { byte[] o = new byte[n]; Buffer.BlockCopy(t, 0, o, 0, n); b.Write(o); }

    static double[] Tri(string f, out int n) { byte[] z = File.ReadAllBytes(f); n = BitConverter.ToInt32(z, 0); float[] p = new float[9 * n]; Buffer.BlockCopy(z, 4, p, 0, 36 * n); double[] d = new double[9 * n]; for (int i = 0; i < d.Length; i++) d[i] = 1000.0 * p[i]; return d; }
    static void Ecart(string[] a)
    {
        int na, nb; double[] A = Tri(a[1], out na), B = Tri(a[2], out nb); int[] ta = new int[3 * na], tb = new int[3 * nb]; for (int i = 0; i < ta.Length; i++) ta[i] = i; for (int i = 0; i < tb.Length; i++) tb[i] = i; double[] sa = new double[na], sb = new double[nb]; double[] ga = Outils.Normales(A, ta, na, sa), gb = Outils.Normales(B, tb, nb, sb); int[] o = new int[nb]; for (int i = 0; i < nb; i++) o[i] = i;
        Arbre ar = new Arbre(B, tb, gb, o); int np = int.Parse(a[3]); double[] cum = new double[na]; double s = 0; for (int i = 0; i < na; i++) { s += sa[i]; cum[i] = s; } Random r = new Random(7); double[] P = new double[3 * np]; int[] ft = new int[np];
        for (int i = 0; i < np; i++) { int t = Array.BinarySearch(cum, r.NextDouble() * s); if (t < 0) t = ~t; t = Math.Min(t, na - 1); double u = r.NextDouble(), v = r.NextDouble(); if (u + v > 1) { u = 1 - u; v = 1 - v; } for (int k = 0; k < 3; k++) P[3 * i + k] = A[9 * t + k] * (1 - u - v) + A[9 * t + 3 + k] * u + A[9 * t + 6 + k] * v; ft[i] = t; }
        double[] D = new double[np]; ParallelOptions po = new ParallelOptions(); po.MaxDegreeOfParallelism = int.Parse(a[4]); Parallel.For(0, (np + 255) / 256, po, delegate(int bloc) { int[] pile = new int[512]; double[] w = new double[3]; for (int i = 256 * bloc; i < Math.Min(np, 256 * bloc + 256); i++) { double d2; ar.Proche(P[3 * i], P[3 * i + 1], P[3 * i + 2], 0, 0, 0, 0, pile, w, out d2); D[i] = Math.Sqrt(d2); } });
        double moy = 0; foreach (double d in D) moy += d / np; Array.Sort(D); Console.WriteLine(string.Format(CultureInfo.InvariantCulture, "ecart en mm : moyen {0:F3}, 90 % {1:F3}, 99 % {2:F2}, 99,9 % {3:F2}, maxi {4:F1}", moy, D[(int)(.9 * np)], D[(int)(.99 * np)], D[(int)(.999 * np)], D[np - 1]));
    }
}
