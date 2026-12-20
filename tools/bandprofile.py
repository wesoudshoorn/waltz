"""Column-profile letter segmentation for a lettering band in a photo.

Prints per-letter bounding boxes so widths/heights can be measured numerically
instead of by eye. Works on relief lettering by using local gradient energy
(highlight+shadow edges) rather than raw brightness.
"""
import sys, cv2, numpy as np

def energy(im, blur=3):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    g = cv2.GaussianBlur(g, (blur, blur), 0)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    e = np.sqrt(gx*gx + gy*gy)
    e = cv2.GaussianBlur(e, (9, 9), 0)
    e -= e.min(); e /= max(e.max(), 1e-6)
    return e

def run(path, x0, y0, x1, y1, thr=0.30, gap=4, minw=5):
    im = cv2.imread(path)[y0:y1, x0:x1]
    e = energy(im)
    mask = (e > thr).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5,5), np.uint8))
    col = mask.sum(axis=0)
    on = col > (0.06 * mask.shape[0])
    runs, s = [], None
    for i, v in enumerate(on):
        if v and s is None: s = i
        if not v and s is not None:
            runs.append((s, i)); s = None
    if s is not None: runs.append((s, len(on)))
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] <= gap: merged[-1] = (merged[-1][0], r[1])
        else: merged.append(list(r)); merged[-1] = tuple(merged[-1])
    merged = [r for r in merged if r[1]-r[0] >= minw]
    print(f"{path}  band x[{x0},{x1}) y[{y0},{y1})   {len(merged)} runs")
    print(f"{'i':>3} {'x0':>5} {'x1':>5} {'w':>4} {'ytop':>5} {'ybot':>5} {'h':>4}")
    out=[]
    for i,(a,b) in enumerate(merged):
        sub = mask[:, a:b]
        rows = np.where(sub.sum(axis=1) > 0)[0]
        yt, yb = (rows[0], rows[-1]) if len(rows) else (0,0)
        print(f"{i:>3} {x0+a:>5} {x0+b:>5} {b-a:>4} {y0+yt:>5} {y0+yb:>5} {yb-yt:>4}")
        out.append((x0+a, x0+b, y0+yt, y0+yb))
    return out

if __name__ == "__main__":
    a = sys.argv[1:]
    run(a[0], *[int(v) for v in a[1:5]], thr=float(a[5]) if len(a)>5 else 0.30,
        gap=int(a[6]) if len(a)>6 else 4, minw=int(a[7]) if len(a)>7 else 5)
