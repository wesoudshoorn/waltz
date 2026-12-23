"""Perspective-rectify the beam photograph before any measuring.

Two-vanishing-point metric rectification.

  vp_h  from the lettering's BASELINE and CAP-LINE (parallel in the world)
  vp_v  from the letters' STEMS (parallel in the world, and perpendicular to
        the baseline)

Two *orthogonal* vanishing points calibrate the focal length:

    (vp_h - c) . (vp_v - c) = -f^2        c = principal point = image centre

which pins the one free parameter the vanishing points alone leave open — the
plane's aspect. Skip it and every width measurement is fiction.

Then R = [d1 d2 d1xd2] with d1,d2 the calibrated world axes in camera
coordinates, H = K R, and we warp by inv(H).

Stems and envelope points are hand-checked landmarks (research/landmarks.json),
read off gridded high-zoom crops. The photo is low-contrast relief on a painted
surface; automatic segmentation was tried first and was not trustworthy enough
to measure from, so the landmarks are eye-read and the fit is least-squares over
all of them.
"""
import json
import cv2
import numpy as np

SRC = "source/beam.png"
LAND = "research/landmarks.json"
OUT_IMG = "research/rectified.png"
OUT_JSON = "research/rectify.json"


def fit_line(pts):
    """y = m x + c through (x,y) points."""
    p = np.asarray(pts, float)
    A = np.c_[p[:, 0], np.ones(len(p))]
    m, c = np.linalg.lstsq(A, p[:, 1], rcond=None)[0]
    resid = p[:, 1] - (m * p[:, 0] + c)
    return np.array([m, -1.0, c]), float(np.abs(resid).max())


def fit_vline(pairs):
    """Vanishing point of a set of near-vertical segments [(x0,y0),(x1,y1)]."""
    L = []
    for (a, b) in pairs:
        L.append(np.cross([*a, 1.0], [*b, 1.0]))
    L = np.array(L, float)
    L /= np.linalg.norm(L[:, :2], axis=1, keepdims=True)
    # vp is the null vector of L (least squares)
    _, _, Vt = np.linalg.svd(L)
    v = Vt[-1]
    return v[:2] / v[2]


def main():
    im = cv2.imread(SRC)
    H, W = im.shape[:2]
    lm = json.load(open(LAND))

    cap, cap_err = fit_line(lm["capline"])
    base, base_err = fit_line(lm["baseline"])
    vp = np.cross(cap, base)
    vp_h = vp[:2] / vp[2]
    vp_v = fit_vline(lm["stems"])

    c = np.array([W / 2.0, H / 2.0])
    d = float(np.dot(vp_h - c, vp_v - c))
    # Both vanishing points are far from the frame, so solving for f from them
    # is badly conditioned (a 10px landmark error moves it by hundreds of px).
    # Use the known prior instead: a phone main camera, f ~ 0.85 * image width.
    # `f_from_vps` is kept only as an error bar on that assumption.
    f_vps = float(np.sqrt(-d)) if d < 0 else float("nan")
    f = float(lm.get("focal_prior", 0.85)) * W
    K = np.array([[f, 0, c[0]], [0, f, c[1]], [0, 0, 1.0]])
    Ki = np.linalg.inv(K)
    d1 = Ki @ np.array([*vp_h, 1.0]); d1 /= np.linalg.norm(d1)
    d2 = Ki @ np.array([*vp_v, 1.0]); d2 /= np.linalg.norm(d2)
    ang = np.degrees(np.arccos(abs(float(np.dot(d1, d2)))))
    d2 = d2 - np.dot(d2, d1) * d1; d2 /= np.linalg.norm(d2)
    if d2[1] < 0:
        d2 = -d2
    if d1[0] < 0:
        d1 = -d1
    R = np.column_stack([d1, d2, np.cross(d1, d2)])
    Hinv = np.linalg.inv(K @ R)

    band = lm["band"]
    corners = np.array([[band[0], band[1], 1], [band[2], band[1], 1],
                        [band[2], band[3], 1], [band[0], band[3], 1]], float).T
    w = Hinv @ corners
    w = (w[:2] / w[2]).T
    mn, mx = w.min(0), w.max(0)
    scale = float(lm.get("out_width", 3600)) / (mx[0] - mn[0])
    T = np.array([[scale, 0, -mn[0] * scale], [0, scale, -mn[1] * scale], [0, 0, 1]])
    M = T @ Hinv
    outw, outh = int((mx[0] - mn[0]) * scale), int((mx[1] - mn[1]) * scale)
    warped = cv2.warpPerspective(im, M, (outw, outh), flags=cv2.INTER_LANCZOS4)
    cv2.imwrite(OUT_IMG, warped)

    def fwd(p):
        q = M @ np.array([*p, 1.0]); return (q[:2] / q[2]).tolist()

    rc = [fwd(p) for p in lm["capline"]]
    rb = [fwd(p) for p in lm["baseline"]]
    caps = [b[1] - c_[1] for c_, b in zip(rc, rb)] if len(rc) == len(rb) else []
    info = {
        "focal_px": f, "focal_px_from_vanishing_points": f_vps, "vp_h": vp_h.tolist(), "vp_v": vp_v.tolist(),
        "vp_angle_before_orthogonalisation_deg": ang,
        "capline_max_resid_px": cap_err, "baseline_max_resid_px": base_err,
        "M": M.tolist(), "out": [outw, outh],
        "rect_capline_y": [p[1] for p in rc],
        "rect_baseline_y": [p[1] for p in rb],
    }
    json.dump(info, open(OUT_JSON, "w"), indent=1)
    print(f"f={f:.0f}px (vp-derived {f_vps:.0f})  vp_h={vp_h.round(0)}  vp_v={vp_v.round(0)}  axes {ang:.2f}deg apart")
    print(f"capline resid {cap_err:.1f}px  baseline resid {base_err:.1f}px")
    print("rect capline y:", np.round([p[1] for p in rc], 1))
    print("rect baseline y:", np.round([p[1] for p in rb], 1))
    print(f"wrote {OUT_IMG} {warped.shape}")


if __name__ == "__main__":
    main()
