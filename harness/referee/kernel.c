/* The referee's inner loops. Compiled on first use by referee/geometry.py with
   -ffp-contract=off, so an Apple Silicon and an Intel machine get the same
   answers (the fused multiply-add that once made the font build differ). */
#include <math.h>

static double seg_d2(double px, double py, const double *s) {
    double ax = s[0], ay = s[1], dx = s[2] - ax, dy = s[3] - ay;
    double l = dx * dx + dy * dy, t = 0;
    if (l > 0) {
        t = ((px - ax) * dx + (py - ay) * dy) / l;
        t = t < 0 ? 0 : t > 1 ? 1 : t;
    }
    double x = px - ax - t * dx, y = py - ay - t * dy;
    return x * x + y * y;
}

/* Directed Hausdorff distance: how far the worst of n points is from the
   nearest of m segments. Writes the worst point's index. The search starts at
   the previous point's nearest segment and stops as soon as a segment is
   closer than the worst so far, which makes it near linear for close shapes. */
double directed(const double *pts, int n, const double *segs, int m, int *worst) {
    double cmax = -1;
    int last = 0;
    *worst = 0;
    for (int i = 0; i < n; i++) {
        double px = pts[2 * i], py = pts[2 * i + 1], best = INFINITY;
        int bj = last;
        for (int k = 0; k < m; k++) {
            int off = (k & 1) ? (k + 1) / 2 : -(k / 2);
            int j = (last + off) % m;
            if (j < 0) j += m;
            double d = seg_d2(px, py, segs + 4 * j);
            if (d < best) {
                best = d;
                bj = j;
                if (best <= cmax) break;
            }
        }
        last = bj;
        if (best > cmax) {
            cmax = best;
            *worst = i;
        }
    }
    return cmax < 0 ? 0 : sqrt(cmax);
}

static double side(const double *a, const double *b, const double *c) {
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
}

static double extent(const double *p, int n, int from, int count) {
    double x0 = INFINITY, y0 = INFINITY, x1 = -INFINITY, y1 = -INFINITY;
    for (int k = 0; k < count; k++) {
        const double *q = p + 2 * ((from + k) % n);
        if (q[0] < x0) x0 = q[0];
        if (q[0] > x1) x1 = q[0];
        if (q[1] < y0) y0 = q[1];
        if (q[1] > y1) y1 = q[1];
    }
    return fmax(x1 - x0, y1 - y0);
}

/* Places where a closed polygon crosses itself and pinches off a loop bigger
   than minloop units. Smaller loops are integer rounding, not a shape. */
int crossings(const double *p, int n, double minloop, double *where) {
    int count = 0;
    for (int i = 0; i < n; i++) {
        const double *a = p + 2 * i, *b = p + 2 * ((i + 1) % n);
        double lx = fmin(a[0], b[0]), hx = fmax(a[0], b[0]);
        double ly = fmin(a[1], b[1]), hy = fmax(a[1], b[1]);
        for (int j = i + 2; j < n; j++) {
            if (i == 0 && j == n - 1) continue;
            const double *c = p + 2 * j, *d = p + 2 * ((j + 1) % n);
            if (fmin(c[0], d[0]) > hx || fmax(c[0], d[0]) < lx ||
                fmin(c[1], d[1]) > hy || fmax(c[1], d[1]) < ly) continue;
            double s1 = side(a, b, c), s2 = side(a, b, d);
            double s3 = side(c, d, a), s4 = side(c, d, b);
            if (s1 * s2 < 0 && s3 * s4 < 0) {
                if (extent(p, n, i + 1, j - i) > minloop &&
                    extent(p, n, j + 1, n - (j - i)) > minloop) {
                    if (!count) {
                        double t = s3 / (s3 - s4);
                        where[0] = a[0] + t * (b[0] - a[0]);
                        where[1] = a[1] + t * (b[1] - a[1]);
                    }
                    count++;
                }
            }
        }
    }
    return count;
}

/* Douglas-Peucker on an open run p[lo..hi], marking the points to keep. */
void simplify(const double *p, int lo, int hi, double eps, unsigned char *keep) {
    while (hi - lo > 1) {
        double s[4] = {p[2 * lo], p[2 * lo + 1], p[2 * hi], p[2 * hi + 1]};
        double best = -1;
        int at = lo;
        for (int i = lo + 1; i < hi; i++) {
            double d = seg_d2(p[2 * i], p[2 * i + 1], s);
            if (d > best) {
                best = d;
                at = i;
            }
        }
        if (best <= eps * eps) return;
        keep[at] = 1;
        simplify(p, lo, at, eps, keep);
        lo = at;
    }
}

/* How many times two closed polygons cross each other. */
int between(const double *a, int na, const double *b, int nb) {
    int count = 0;
    for (int i = 0; i < na; i++) {
        const double *p = a + 2 * i, *q = a + 2 * ((i + 1) % na);
        double lx = fmin(p[0], q[0]), hx = fmax(p[0], q[0]);
        double ly = fmin(p[1], q[1]), hy = fmax(p[1], q[1]);
        for (int j = 0; j < nb; j++) {
            const double *c = b + 2 * j, *d = b + 2 * ((j + 1) % nb);
            if (fmin(c[0], d[0]) > hx || fmax(c[0], d[0]) < lx ||
                fmin(c[1], d[1]) > hy || fmax(c[1], d[1]) < ly) continue;
            if (side(p, q, c) * side(p, q, d) < 0 && side(c, d, p) * side(c, d, q) < 0) count++;
        }
    }
    return count;
}

/* The distance from each of n points to the nearest of m segments. */
void nearest(const double *pts, int n, const double *segs, int m, double *out) {
    for (int i = 0; i < n; i++) {
        double best = INFINITY;
        for (int j = 0; j < m; j++) {
            double d = seg_d2(pts[2 * i], pts[2 * i + 1], segs + 4 * j);
            if (d < best) best = d;
        }
        out[i] = sqrt(best);
    }
}
