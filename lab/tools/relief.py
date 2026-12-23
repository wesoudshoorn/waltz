"""Turn a photo of relief (cast/rolled) lettering into a clean binary mask.

Relief letters show as a highlight edge on the lit side and a shadow edge on the
other, with the letter *face* at background brightness. So brightness alone does
not segment them; the pair of edges does. We build gradient energy, close across
the letter body, then keep the filled interiors.
"""
import sys, cv2, numpy as np

def mask(im, thr=0.22, close=15, blur=5, open_=3):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    g = cv2.GaussianBlur(g, (blur, blur), 0)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=5)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=5)
    e = np.sqrt(gx*gx + gy*gy)
    e = cv2.GaussianBlur(e, (7, 7), 0)
    e = (e - e.min()) / max(e.max() - e.min(), 1e-6)
    m = (e > thr).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close, close)))
    if open_ > 1:
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (open_, open_)))
    return m

if __name__ == "__main__":
    a = sys.argv
    im = cv2.imread(a[1])
    x0,y0,x1,y1 = [int(v) for v in a[3:7]]
    sub = im[y0:y1, x0:x1]
    kw = dict(thr=float(a[7]) if len(a)>7 else 0.22,
              close=int(a[8]) if len(a)>8 else 15,
              blur=int(a[9]) if len(a)>9 else 5)
    m = mask(sub, **kw)
    z = float(a[10]) if len(a)>10 else 2.0
    vis = np.hstack([cv2.cvtColor(cv2.cvtColor(sub, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR),
                     cv2.cvtColor(m, cv2.COLOR_GRAY2BGR)])
    cv2.imwrite(a[2], cv2.resize(vis, None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST))
    print(a[2], vis.shape)
