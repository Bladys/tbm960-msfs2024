/* serre.c : range des ilots UV dans un carre, au plus serre (formes exactes, quatre quarts de tour).
   serre <entree.bin> <sortie.bin> <cote px> <marge px> <echelle de depart px/unite> <essais>
   entree : int32 n ; puis n fois : int32 nt, nt x 6 float32 (u, v des trois coins, coin bas gauche de l'ilot en 0,0)
   sortie : float32 echelle ; puis n fois : int32 quart de tour, float32 x, float32 y (pixels, coin bas gauche de l'ilot tourne)
   L'ilot est dessine case par case (toute case touchee compte), epaissi de la moitie de la marge, puis pose a la premiere place libre en partant du bas. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
typedef uint64_t u64;
typedef struct { int nt, d; float *t; float w, h; double aire; } Ilot;      /* d : demi-marge en pixels, plus grande pour les grands ilots, qu'on voit de loin sur une image reduite */
typedef struct { int w, h, nw; u64 *b; int *run; int nrun; int *lmax; long plein; } Masque;   /* run : (ligne, debut, longueur) tries pour echouer vite */
static int G, NW, HMAX; static u64 *occ; static int *libre_;
static void tourne(const Ilot *I, int q, float u, float v, float *x, float *y) { if (q == 0) { *x = u; *y = v; } else if (q == 1) { *x = I->h - v; *y = u; } else if (q == 2) { *x = I->w - u; *y = I->h - v; } else { *x = v; *y = I->w - u; } }
static int cmp_run(const void *a, const void *b) { const int *p = a, *q = b; return q[2] - p[2]; }
static Masque dessine(const Ilot *I, int q, double e, int d) {      /* e : cases par unite */
    Masque M; double W = (q & 1 ? I->h : I->w) * e, H = (q & 1 ? I->w : I->h) * e; int w = (int)floor(W) + 1 + 2 * d, h = (int)floor(H) + 1 + 2 * d, i, k, r; M.w = w; M.h = h; M.nw = (w + 63) / 64;
    unsigned char *g = calloc((size_t)w * h, 1), *g2;
    for (i = 0; i < I->nt; i++) {
        double x[3], y[3], ymin = 1e30, ymax = -1e30;
        for (k = 0; k < 3; k++) { float a, b; tourne(I, q, I->t[6 * i + 2 * k], I->t[6 * i + 2 * k + 1], &a, &b); x[k] = a * e; y[k] = b * e; if (y[k] < ymin) ymin = y[k]; if (y[k] > ymax) ymax = y[k]; }
        int r0 = (int)floor(ymin + 1e-6), r1 = (int)floor(ymax - 1e-6); if (r1 < r0) r1 = r0; if (r0 < 0) r0 = 0;
        for (r = r0; r <= r1 && r < h - 2 * d; r++) {
            double lo = 1e30, hi = -1e30, y0 = r, y1 = r + 1;
            for (k = 0; k < 3; k++) {
                int j = (k + 1) % 3; double ax = x[k], ay = y[k], bx = x[j], by = y[j];
                if (ay >= y0 && ay <= y1) { if (ax < lo) lo = ax; if (ax > hi) hi = ax; }
                if ((ay < y0 && by > y0) || (by < y0 && ay > y0)) { double t = (y0 - ay) / (by - ay), z = ax + t * (bx - ax); if (z < lo) lo = z; if (z > hi) hi = z; }
                if ((ay < y1 && by > y1) || (by < y1 && ay > y1)) { double t = (y1 - ay) / (by - ay), z = ax + t * (bx - ax); if (z < lo) lo = z; if (z > hi) hi = z; }
            }
            if (hi < lo) continue;
            int c0 = (int)floor(lo + 1e-6), c1 = (int)floor(hi - 1e-6); if (c0 < 0) c0 = 0; if (c1 < c0) c1 = c0; if (c1 >= w - 2 * d) c1 = w - 2 * d - 1; if (c0 <= c1) memset(g + (size_t)(r + d) * w + c0 + d, 1, c1 - c0 + 1);
        }
    }
    for (k = 0; k < d; k++) {      /* epaissi d'une case dans les huit directions, d fois */
        g2 = calloc((size_t)w * h, 1); int x, y;
        for (y = 0; y < h; y++) for (x = 0; x < w; x++) if (g[(size_t)y * w + x]) { int a, b; for (b = y ? y - 1 : 0; b <= y + 1 && b < h; b++) for (a = x ? x - 1 : 0; a <= x + 1 && a < w; a++) g2[(size_t)b * w + a] = 1; }
        free(g); g = g2;
    }
    M.b = calloc((size_t)M.nw * h, 8); int cap = 64; M.run = malloc(cap * 3 * sizeof(int)); M.nrun = 0; M.lmax = calloc(h, sizeof(int)); M.plein = 0;
    for (r = 0; r < h; r++) { int x = 0; while (x < w) { if (!g[(size_t)r * w + x]) { x++; continue; } int a = x; while (x < w && g[(size_t)r * w + x]) { M.b[(size_t)r * M.nw + x / 64] |= 1ULL << (x & 63); x++; } if (M.nrun == cap) { cap *= 2; M.run = realloc(M.run, cap * 3 * sizeof(int)); } M.run[3 * M.nrun] = r; M.run[3 * M.nrun + 1] = a; M.run[3 * M.nrun + 2] = x - a; M.nrun++; M.plein += x - a; if (x - a > M.lmax[r]) M.lmax[r] = x - a; } }
    free(g); qsort(M.run, M.nrun, 3 * sizeof(int), cmp_run); return M;
}
static void libere(Masque *M) { free(M->b); free(M->run); free(M->lmax); }
static inline void ou_decale(u64 *v, int c) {      /* v |= v >> c */
    int m = c / 64, s = c & 63, i; if (s == 0) for (i = 0; i + m < NW; i++) v[i] |= v[i + m]; else { for (i = 0; i + m + 1 < NW; i++) v[i] |= (v[i + m] >> s) | (v[i + m + 1] << (64 - s)); if (i + m < NW) v[i] |= v[i + m] >> s; }
}
static int cherche(const Masque *M, int ymax, int *px, int *py) {      /* premiere place libre, y croissant ; ymax : on ne cherche pas au-dela */
    u64 F[80], v[80]; int y, i, k; int L0 = M->run[2], r0 = M->run[0];
    for (y = 0; y + M->h <= HMAX && y <= ymax; y++) {
        if (libre_[y + r0] < L0) continue;
        int ok = 1; for (i = 0; i < M->h; i += (M->h > 24 ? M->h / 12 : 1)) if (libre_[y + i] < M->lmax[i]) { ok = 0; break; } if (!ok) continue;
        int np = G - M->w + 1; for (i = 0; i < NW; i++) F[i] = np >= 64 * (i + 1) ? ~0ULL : np <= 64 * i ? 0 : ((1ULL << (np & 63)) - 1);
        int vide = 0;
        for (k = 0; k < M->nrun; k++) {
            int kk = M->nrun > 16 ? (int)(((long long)k * 7919) % M->nrun) : k; if (M->nrun % 7919 == 0) kk = k; const int *q = M->run + 3 * kk; const u64 *o = occ + (size_t)(y + q[0]) * NW; int L = q[2], c = 1; memcpy(v, o, NW * 8);
            while (c * 2 <= L) { ou_decale(v, c); c *= 2; } if (L > c) ou_decale(v, L - c);
            int m = q[1] / 64, s = q[1] & 63; u64 t = 0;
            if (s == 0) { for (i = 0; i + m < NW; i++) { F[i] &= ~v[i + m]; t |= F[i]; } } else { for (i = 0; i + m + 1 < NW; i++) { F[i] &= ~((v[i + m] >> s) | (v[i + m + 1] << (64 - s))); t |= F[i]; } if (i + m < NW) { F[i] &= ~(v[i + m] >> s); t |= F[i]; i++; } }
            for (; i < NW; i++) t |= F[i];
            if (!t) { vide = 1; break; }
        }
        if (vide) continue;
        for (i = 0; i < NW; i++) if (F[i]) { *px = 64 * i + __builtin_ctzll(F[i]); *py = y; return 1; }
    }
    return 0;
}
static void pose(const Masque *M, int x, int y) {
    int r, i, m = x / 64, s = x & 63;
    for (r = 0; r < M->h; r++) { u64 *o = occ + (size_t)(y + r) * NW; const u64 *b = M->b + (size_t)r * M->nw; for (i = 0; i < M->nw; i++) if (b[i]) { o[i + m] |= b[i] << s; if (s && i + m + 1 < NW) o[i + m + 1] |= b[i] >> (64 - s); }
        int best = 0, run = 0, c; for (i = 0; i < NW; i++) { u64 w = o[i]; if (w == 0) { run += 64; continue; } if (w == ~0ULL) { if (run > best) best = run; run = 0; continue; } for (c = 0; c < 64; c++) if (w >> c & 1) { if (run > best) best = run; run = 0; } else run++; } if (run > best) best = run; libre_[y + r] = best; }
}
static Ilot *T; static int n; static double *cle;
static double hasard(unsigned *g) { *g = *g * 1664525u + 1013904223u; return (*g >> 8) / 16777216.0; }      /* suite toujours la meme : le rangement est reproductible */
static int cmp_cle(const void *a, const void *b) { double x = cle[*(const int *)a], y = cle[*(const int *)b]; return x < y ? 1 : x > y ? -1 : 0; }
static int range(double ech, double casepx, int ordre, int *rq, float *rx, float *ry, double *remp, int borne) {      /* rend la hauteur utilisee en cases */
    int i, q, haut = 0; double e = ech / casepx, s = 0; unsigned graine = 12345u + 7919u * (unsigned)ordre; int *id = malloc(n * sizeof(int)); cle = malloc(n * sizeof(double)); memset(occ, 0, (size_t)NW * HMAX * 8); for (i = 0; i < HMAX; i++) libre_[i] = G;
    for (i = 0; i < n; i++) { id[i] = i; double m = T[i].w > T[i].h ? T[i].w : T[i].h, p = T[i].w > T[i].h ? T[i].h : T[i].w; int o = ordre & 3; cle[i] = o == 0 ? m * p : o == 1 ? m : o == 2 ? m + p : T[i].aire + .15 * m * m; if (ordre > 3) cle[i] *= exp((o == 0 || o == 3 ? .9 : .45) * (hasard(&graine) - .5)); }
    qsort(id, n, sizeof(int), cmp_cle);
    for (i = 0; i < n; i++) {
        Ilot *I = T + id[i]; int d = casepx > 1.5 ? (I->d + 1) / 2 : I->d; double grand = (I->w > I->h ? I->w : I->h) * e / G; int sens = ordre > 3 && grand > .10 && hasard(&graine) < .55 ? (hasard(&graine) < .5) : -1; int bq = -1,      /* grands ilots : couches ou debout, au hasard */
           bx = 0, by = 0, bs = 1 << 30; Masque B; memset(&B, 0, sizeof B);
        for (q = 0; q < 4; q++) { if (sens >= 0 && (q & 1) != sens) continue; Masque M = dessine(I, q, e, d); int x, y; if (M.w <= G && cherche(&M, bs == 1 << 30 ? HMAX : bs - M.h, &x, &y) && y + M.h < bs) { if (bq >= 0) libere(&B); B = M; bq = q; bx = x; by = y; bs = y + M.h; } else libere(&M); }
        if (bq < 0 || (borne && bs > borne)) { if (bq >= 0) libere(&B); free(id); free(cle); return -1; }
        pose(&B, bx, by); if (by + B.h > haut) haut = by + B.h; s += B.plein; rq[id[i]] = bq; rx[id[i]] = (float)((bx + d) * casepx); ry[id[i]] = (float)((by + d) * casepx); libere(&B);
    }
    *remp = s / ((double)G * haut); free(id); free(cle); return haut;
}
int main(int c, char **a) {
    FILE *f = fopen(a[1], "rb"); int cote = atoi(a[3]), i, k; double marge = atof(a[4]), ech = atof(a[5]); int essais = c > 6 ? atoi(a[6]) : 4; if (!f || fread(&n, 4, 1, f) != 1) { printf("lecture impossible\n"); return 1; } T = calloc(n, sizeof(Ilot)); double tot = 0;
    for (i = 0; i < n; i++) { Ilot *I = T + i; if (fread(&I->nt, 4, 1, f) != 1) return 1; I->t = malloc((size_t)I->nt * 24); if (fread(I->t, 24, I->nt, f) != (size_t)I->nt) return 1; for (k = 0; k < I->nt; k++) { float *t = I->t + 6 * k; int j; for (j = 0; j < 3; j++) { if (t[2 * j] > I->w) I->w = t[2 * j]; if (t[2 * j + 1] > I->h) I->h = t[2 * j + 1]; } I->aire += fabs((t[2] - t[0]) * (t[5] - t[1]) - (t[3] - t[1]) * (t[4] - t[0])) / 2; } tot += I->aire; }
    fclose(f); int nd[3] = {0, 0, 0}; for (i = 0; i < n; i++) { Ilot *I = T + i; double l = I->aire / (I->w > I->h ? I->w : I->h) * sqrt(.8 * cote * cote / tot); int b = (int)ceil(marge / 2 - 1e-9); k = l > 70 ? 2 : l > 26 ? 1 : 0; nd[k]++; I->d = b + (k == 2 ? 3 : k); } printf("demi-marges : %d ilots a %g px, %d a +1, %d a +3\n", nd[0], ceil(marge / 2 - 1e-9), nd[1], nd[2]); int *rq = malloc(n * 4), *mq = malloc(n * 4); float *rx = malloc(n * 4), *ry = malloc(n * 4), *mx = malloc(n * 4), *my = malloc(n * 4); double best = 0, remp;
    /* 1) demi-definition : beaucoup d'ordres de pose, chacun a une echelle un peu plus grande que la meilleure deja tenue ; abandon des qu'un ilot depasse le carre */
    G = cote / 2; NW = G / 64; HMAX = G; occ = malloc((size_t)NW * HMAX * 8); libre_ = malloc(HMAX * sizeof(int)); int nt = 0, L[64]; double E[64], e = c > 7 ? atof(a[7]) : sqrt(.80 * cote * cote / tot), depart = e, b2 = 0;
    for (k = 0; k < essais || (!nt && k < 4 * essais + 80); k++) {
        if (b2 > 0) e = b2 * 1.006; int h = range(e, 2.0, k, rq, rx, ry, &remp, G);
        if (h < 0 || h > G) { if (b2 <= 0 && k % 2 == 1) e *= .985; continue; }
        while (h >= 0 && h <= G) { b2 = e; e *= 1.006; h = range(e, 2.0, k, rq, rx, ry, &remp, G); }
        if (nt == 64) { memmove(L, L + 1, 63 * sizeof(int)); memmove(E, E + 1, 63 * sizeof(double)); nt--; } L[nt] = k; E[nt++] = b2; printf("ordre %d : echelle %.3f, dessin %.3f\n", k, b2, tot * b2 * b2 / cote / cote); fflush(stdout);
    }
    if (!nt) { printf("rien ne tient a partir de %.3f\n", depart); return 2; }
    /* 2) pleine definition : les trois meilleurs ordres, du plus grand au plus petit */
    free(occ); free(libre_); G = cote; NW = G / 64; HMAX = G; occ = malloc((size_t)NW * HMAX * 8); libre_ = malloc(HMAX * sizeof(int)); int j;
    for (j = 0; j < 3 && j < nt; j++) {
        double x = best > 0 ? best * 1.003 : E[nt - 1 - j] * 1.012; int fois;
        for (fois = 0; fois < 9; fois++) { int h = range(x, 1.0, L[nt - 1 - j], rq, rx, ry, &remp, G); int va = h >= 0 && h <= G; printf("plein, ordre %d : echelle %.3f %s\n", L[nt - 1 - j], x, va ? "tient" : "non"); fflush(stdout);
            if (va) { best = x; memcpy(mq, rq, n * 4); memcpy(mx, rx, n * 4); memcpy(my, ry, n * 4); x *= 1.004; } else { if (best > 0) break; x *= .994; } }
    }
    if (best <= 0) { printf("rien ne tient\n"); return 2; }
    f = fopen(a[2], "wb"); float b = (float)best; fwrite(&b, 4, 1, f); for (i = 0; i < n; i++) { fwrite(mq + i, 4, 1, f); fwrite(mx + i, 4, 1, f); fwrite(my + i, 4, 1, f); } fclose(f); printf("retenu : %.3f px/unite, dessin %.3f du carre\n", best, tot * best * best / cote / cote); return 0;
}
