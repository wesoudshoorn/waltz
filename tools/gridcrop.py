"""Zoomed, contrast-enhanced crop with a labelled pixel grid, for reading coordinates by eye."""
import sys, cv2, numpy as np

def enhance(im, clip=4.0, tile=10):
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB); l,a,b = cv2.split(lab)
    l = cv2.createCLAHE(clipLimit=clip, tileGridSize=(tile,tile)).apply(l)
    out = cv2.cvtColor(cv2.merge((l,a,b)), cv2.COLOR_LAB2BGR)
    g = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY)
    return cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)

def gridcrop(src, out, x0,y0,x1,y1, zoom=3.0, step=25, label=100):
    im = enhance(cv2.imread(src))
    c = im[y0:y1, x0:x1]
    c = cv2.resize(c, None, fx=zoom, fy=zoom, interpolation=cv2.INTER_LANCZOS4)
    H,W = c.shape[:2]
    for x in range(x0 - x0%step, x1+1, step):
        px = int((x-x0)*zoom)
        if not 0 <= px < W: continue
        major = x % label == 0
        cv2.line(c,(px,0),(px,H),(0,0,255) if major else (0,170,255), 2 if major else 1)
        if major: cv2.putText(c,str(x),(px+3,20),0,0.5,(0,0,255),2)
    for y in range(y0 - y0%step, y1+1, step):
        py = int((y-y0)*zoom)
        if not 0 <= py < H: continue
        major = y % label == 0
        cv2.line(c,(0,py),(W,py),(255,0,0) if major else (255,170,0), 2 if major else 1)
        if major: cv2.putText(c,str(y),(3,py-4),0,0.5,(255,0,0),2)
    cv2.imwrite(out, c); print(out, c.shape)

if __name__ == "__main__":
    a = sys.argv[1:]
    gridcrop(a[0], a[1], *[int(v) for v in a[2:6]], zoom=float(a[6]) if len(a)>6 else 3.0,
             step=int(a[7]) if len(a)>7 else 25, label=int(a[8]) if len(a)>8 else 100)
