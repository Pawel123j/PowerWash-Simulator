"""Stylised 2D bust portraits for ZMYWAK, painted from Tools/Blender/portrait_catalogue.py.

    python3 Tools/Portraits2D/paint_portraits.py Tools/Blender Assets/_Project/Art/Portraits [kuba,declan,...]

Replacement for the lost Blender renders: same speaker ids, 512x512 RGBA with a transparent background,
the same identities (skin, hair, haircut, clothes, props). Deterministic: re-running gives identical files.
"""
import math, sys, os
import numpy as np
from PIL import Image

sys.path.insert(0, sys.argv[1])
from portrait_catalogue import PEOPLE, FACE_SHAPES

SS = 2               # supersampling
N = 512 * SS
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / SS   # pixel coords in 512 space

def srgb(c):
    return np.array([max(0.0, v) ** (1 / 2.2) for v in c[:3]], np.float32)

def smooth(d, w=1.0):
    """coverage from signed distance (negative inside)."""
    return np.clip(0.5 - d / w, 0, 1)

class Canvas:
    def __init__(self):
        self.rgb = np.zeros((N, N, 3), np.float32)
        self.a = np.zeros((N, N), np.float32)
    def paint(self, cov, col):
        col = np.asarray(col, np.float32)
        if col.ndim == 1:
            col = col[None, None, :]
        cov = np.clip(cov, 0, 1)
        self.rgb = self.rgb * (1 - cov[..., None]) + col * cov[..., None]
        self.a = self.a + cov * (1 - self.a)

def rot(x, y, cx, cy, deg):
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    dx, dy = x - cx, y - cy
    return cx + dx * c - dy * s, cy + dx * s + dy * c

def ellipse_sdf(x, y, cx, cy, rx, ry):
    nx, ny = (x - cx) / rx, (y - cy) / ry
    r = np.sqrt(nx * nx + ny * ny)
    return (r - 1) * min(rx, ry)

def rrect_sdf(x, y, cx, cy, hw, hh, r):
    qx = np.abs(x - cx) - hw + r
    qy = np.abs(y - cy) - hh + r
    return np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - r

def seg_sdf(x, y, ax, ay, bx, by, r):
    px, py = x - ax, y - ay
    vx, vy = bx - ax, by - ay
    h = np.clip((px * vx + py * vy) / (vx * vx + vy * vy + 1e-9), 0, 1)
    return np.sqrt((px - vx * h) ** 2 + (py - vy * h) ** 2) - r

def poly_sdf(x, y, pts):
    """signed distance to a closed polygon (negative inside)."""
    d = np.full(x.shape, 1e9, np.float32)
    s = np.ones(x.shape, np.float32)
    n = len(pts)
    for i in range(n):
        ax, ay = pts[i]; bx, by = pts[i - 1]
        ex, ey = bx - ax, by - ay
        wx, wy = x - ax, y - ay
        h = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-9), 0, 1)
        d = np.minimum(d, (wx - ex * h) ** 2 + (wy - ey * h) ** 2)
        c1 = y >= ay; c2 = y < by; c3 = ex * wy > ey * wx
        flip = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3)
        s = np.where(flip, -s, s)
    return s * np.sqrt(d)

def hash2(x, y, seed):
    v = np.sin(x * 12.9898 + y * 78.233 + seed * 37.719) * 43758.5453
    return v - np.floor(v)

def shade_ellipsoid(cx, cy, rx, ry, key=(-0.55, -0.6, 0.58), base=0.5):
    nx = np.clip((xx - cx) / rx, -1, 1)
    ny = np.clip((yy - cy) / ry, -1, 1)
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    k = np.array(key, np.float32); k /= np.linalg.norm(k)
    lam = np.clip(nx * k[0] + ny * k[1] + nz * k[2], 0, 1)
    rim = np.clip(nx * 0.7 - ny * 0.2 - nz * 0.4, 0, 1) ** 2   # cool rim from the right
    return base + (1 - base) * lam, rim

def tinted(col, shade, rim=None, rimcol=(0.75, 0.85, 1.0), rimk=0.35):
    c = np.asarray(col, np.float32)
    if c.ndim == 1:
        c = c[None, None, :]
    c = c * shade[..., None]
    if rim is not None:
        c = c + np.asarray(rimcol, np.float32)[None, None, :] * (rim * rimk)[..., None]
    return np.clip(c, 0, 1)

def portrait(pid, p, face):
    cv = Canvas()
    (sx, sy, sz), skull, chin = face
    skin = srgb(p['skin']); hair = srgb(p['hair']); cloth = srgb(p['cloth'])
    build = p.get('build', 1.0); jaw = p.get('jaw', 1.0)
    yaw = p.get('yaw', -18) / 30.0      # -1..1, negative: turned to our left
    tilt = p.get('tilt', 0)
    female = p.get('female', False)
    hx, hy = 256 + yaw * 6, 206           # head centre
    rx, ry = 84 * sx / 1.1 * (0.96 if female else 1.0), 104 * sy / 1.1
    fx = hx - yaw * 14                     # where the face's middle line sits (turned)

    # ---- body and clothes ----
    shw = 190 * build
    body_pts = [(256 - shw, 512), (256 - shw * 0.92, 420), (256 - shw * 0.55, 352), (256 + shw * 0.55, 352),
                (256 + shw * 0.92, 420), (256 + shw, 512)]
    bsh, brim = shade_ellipsoid(256 - 30, 470, shw * 1.1, 180, base=0.55)
    clothes = p['clothes']
    cloth_main = cloth
    if clothes == 'hivis':
        cloth_main = cloth
    body = smooth(poly_sdf(xx, yy, body_pts), 1.2)
    # neck
    neck = smooth(rrect_sdf(xx, yy, hx - yaw * 4, 330, 34 * jaw, 50, 16), 1.2)
    nsh, _ = shade_ellipsoid(hx - 20, 300, 60, 80, base=0.45)
    cv.paint(neck, tinted(skin * 0.86, nsh))
    cv.paint(body, tinted(cloth_main, bsh, brim, rimk=0.22))
    # collar / neckline details
    if clothes in ('sweater', 'cardigan', 'blouse', 'shirt', 'tracksuit', 'hoodie', 'hivis', 'chef', 'suit'):
        pass
    if clothes == 'sweater':
        cv.paint(smooth(np.abs(ellipse_sdf(xx, yy, hx - yaw * 4, 354, 52 * jaw, 22)) - 5, 1.2) * (yy > 340),
                 tinted(cloth_main * 0.8, bsh))
    if clothes == 'hoodie':
        hood = smooth(np.abs(ellipse_sdf(xx, yy, hx - yaw * 4, 360, 88 * jaw, 34)) - 14, 1.2) * (yy > 338)
        cv.paint(hood, tinted(cloth_main * 1.15, bsh))
        for dx in (-22, 22):
            cv.paint(smooth(seg_sdf(xx, yy, hx + dx, 376, hx + dx * 1.1, 460, 2.5), 1.0), srgb((0.8, 0.8, 0.78)))
        if pid == 'kuba':   # the rucksack strap
            cv.paint(smooth(seg_sdf(xx, yy, 256 + shw * 0.62, 360, 256 + shw * 0.45, 512, 16), 1.2), srgb((0.02, 0.02, 0.025)))
    if clothes == 'tracksuit':
        cv.paint(smooth(seg_sdf(xx, yy, hx - yaw * 4, 356, hx - yaw * 4, 512, 2), 1), srgb((0.5, 0.5, 0.52)))
        for side in (-1, 1):
            a = (256 + side * shw * 0.58, 356); b = (256 + side * shw * 0.98, 512)
            for o in (0, 12):
                cv.paint(smooth(seg_sdf(xx, yy, a[0] + side * o * 0.6, a[1] + o * 0.2, b[0] + side * o * 0.2, b[1], 3.2), 1.0),
                         srgb((0.85, 0.85, 0.86)))
        cv.paint(smooth(np.abs(ellipse_sdf(xx, yy, hx - yaw * 4, 352, 46 * jaw, 16)) - 6, 1.2) * (yy > 340), tinted(cloth_main * 1.3, bsh))
    if clothes in ('cardigan', 'suit', 'blouse', 'shirt', 'chef'):
        under = {'cardigan': srgb((0.78, 0.76, 0.7)), 'suit': srgb((0.85, 0.86, 0.88)),
                 'blouse': cloth_main, 'shirt': cloth_main, 'chef': cloth_main}[clothes]
        v = poly_sdf(xx, yy, [(hx - 46, 350), (hx + 46 - yaw * 8, 350), (hx - yaw * 6, 450)])
        if clothes in ('cardigan', 'suit'):
            cv.paint(smooth(v, 1.2), tinted(under, bsh))
        if clothes == 'suit':
            tie = p.get('tie')
            if tie:
                cv.paint(smooth(poly_sdf(xx, yy, [(hx - 9 - yaw * 5, 360), (hx + 9 - yaw * 5, 360), (hx + 13 - yaw * 6, 450),
                                                  (hx - yaw * 6, 470), (hx - 13 - yaw * 6, 450)]), 1.0), tinted(srgb(tie), bsh))
            for side in (-1, 1):
                cv.paint(smooth(poly_sdf(xx, yy, [(hx + side * 46, 350), (hx + side * 70, 366), (hx + side * 22, 470),
                                                  (hx + side * 6, 452)]), 1.0), tinted(cloth_main * 0.75, bsh))
        if clothes in ('blouse', 'shirt', 'chef'):
            for side in (-1, 1):
                cv.paint(smooth(poly_sdf(xx, yy, [(hx + side * 4, 360), (hx + side * 52, 346), (hx + side * 60, 372),
                                                  (hx + side * 14, 392)]), 1.0), tinted(cloth_main * 1.08, bsh))
        if clothes == 'chef':
            for i in range(3):
                for side in (-1, 1):
                    cv.paint(smooth(ellipse_sdf(xx, yy, hx + side * 34 - yaw * 8, 410 + i * 34, 5.5, 5.5), 1.0), srgb((0.3, 0.3, 0.32)))
        if clothes == 'cardigan':
            for i in range(3):
                cv.paint(smooth(ellipse_sdf(xx, yy, hx + 26 - yaw * 8, 430 + i * 30, 4.5, 4.5), 1.0), tinted(cloth_main * 0.5, bsh))
    if clothes == 'hivis':
        vest = srgb((0.9, 0.85, 0.02))
        for side in (-1, 1):
            cv.paint(smooth(poly_sdf(xx, yy, [(hx + side * 40, 352), (256 + side * shw * 0.62, 356), (256 + side * shw * 0.95, 512),
                                              (hx + side * 18, 512)]), 1.2), tinted(vest, bsh))
            cv.paint(smooth(seg_sdf(xx, yy, hx + side * 24, 470, 256 + side * shw * 0.9, 470, 7), 1.0), srgb((0.82, 0.84, 0.86)))
    if p.get('apron'):
        cv.paint(smooth(rrect_sdf(xx, yy, 256 - yaw * 6, 500, shw * 0.55, 70, 18), 1.2), tinted(srgb(p['apron']), bsh))
        for side in (-1, 1):
            cv.paint(smooth(seg_sdf(xx, yy, 256 + side * shw * 0.45, 436, hx + side * 40, 352, 5), 1.0), srgb(p['apron']))
    if p.get('lanyard'):
        for side in (-1, 1):
            cv.paint(smooth(seg_sdf(xx, yy, hx + side * 40, 352, hx - yaw * 6, 450, 3), 1.0), srgb((0.04, 0.12, 0.45)))
        cv.paint(smooth(rrect_sdf(xx, yy, hx - yaw * 6, 478, 22, 28, 4), 1.0), srgb((0.95, 0.95, 0.93)))
        cv.paint(smooth(rrect_sdf(xx, yy, hx - yaw * 6, 470, 14, 9, 2), 1.0), srgb((0.3, 0.45, 0.6)))
    if p.get('pearls'):
        for i in range(15):
            t = -1.1 + i * (2.2 / 14)
            px_ = hx - yaw * 4 + math.sin(t) * 46 * jaw
            py_ = 352 + math.cos(t) * 26
            cv.paint(smooth(ellipse_sdf(xx, yy, px_, py_, 4.2, 4.2), 0.8), srgb((0.92, 0.9, 0.84)))

    # ---- the head (rotated by tilt around the neck) ----
    X, Y = rot(xx, yy, hx, 300, -tilt)
    hw = rx; hh = ry
    # egg: wider at the cheekbones, narrower jaw
    t = np.clip((Y - (hy - hh)) / (2 * hh), 0, 1)
    widen = (1.0 - 0.18 * np.clip((t - 0.55) / 0.45, 0, 1) ** 1.4 * (2 - jaw)) * (skull if False else 1.0)
    head_sdf = ellipse_sdf((X - hx) / widen + hx, Y, hx, hy, hw, hh)
    # ears
    ear_y = hy + 8
    for side in (-1, 1):
        ex = hx + side * hw * 0.98 + (yaw * 10 if side > 0 else yaw * 4)
        cv_cov = smooth(ellipse_sdf(X, Y, ex, ear_y, 13, 22), 1.2)
        esh, _ = shade_ellipsoid(ex - 4, ear_y - 6, 16, 26, base=0.5)
        cv.paint(cv_cov, tinted(skin * 0.92, esh))
        if p.get('earring') and side < 0:
            cv.paint(smooth(np.abs(ellipse_sdf(X, Y, ex, ear_y + 22, 5, 5)) - 1.4, 0.8), srgb((0.85, 0.8, 0.6)))
    hcov = smooth(head_sdf, 1.2)
    hsh, hrim = shade_ellipsoid(hx - 10, hy - 10, hw * 1.05, hh * 1.05)
    cv.paint(hcov, tinted(skin, hsh, hrim, rimk=0.25))
    # blush / cheeks
    for side in (-1, 1):
        cv.paint(smooth(ellipse_sdf(X, Y, fx + side * hw * 0.5, hy + 30, 22, 14), 14) * hcov * 0.25,
                 np.clip(skin * np.array([1.15, 0.8, 0.8]), 0, 1))
    if p.get('stubble') or p.get('beard') == 'full':
        low = smooth(-(Y - (hy + 22)), 10) * hcov
        mouthless = 1 - smooth(ellipse_sdf(X, Y, fx, hy + 58, 26, 10), 6)
        grain = 0.75 + 0.25 * hash2(np.floor(X * 1.5), np.floor(Y * 1.5), 3)
        if p.get('beard') == 'full':
            beard = smooth(ellipse_sdf(X, Y, fx, hy + 52, hw * 0.92, hh * 0.62), 2) * low
            cv.paint(beard * mouthless * 0.95, tinted(hair, hsh * grain))
        else:
            cv.paint(low * mouthless * 0.28, tinted(hair, hsh * grain))
    if p.get('freckles'):
        f = (hash2(np.floor(X / 3), np.floor(Y / 3), 7) > 0.93) * smooth(ellipse_sdf(X, Y, fx, hy + 18, hw * 0.75, 30), 4) * hcov
        cv.paint(f * 0.55, srgb((0.45, 0.18, 0.08)))

    # ---- face ----
    eye_y = hy + 2
    sep = 34 * sx
    lids = p.get('lids', 0.3)
    iris = srgb(p['iris'])
    for side in (-1, 1):
        ex = fx + side * sep + yaw * 3 * side
        ew = 17 * (0.82 if (side > 0 and yaw < 0) else 1.0) * (1 - abs(yaw) * 0.1 if side * yaw > 0 else 1)
        eh = 9.5
        white = smooth(ellipse_sdf(X, Y, ex, eye_y, ew, eh), 1.0)
        cv.paint(white, srgb((0.86, 0.84, 0.8)))
        ix = ex + yaw * 3
        cv.paint(smooth(ellipse_sdf(X, Y, ix, eye_y, 8, 8), 0.9) * white, iris)
        cv.paint(smooth(ellipse_sdf(X, Y, ix, eye_y, 3.6, 3.6), 0.9) * white, srgb((0.01, 0.01, 0.01)))
        cv.paint(smooth(ellipse_sdf(X, Y, ix - 2.5, eye_y - 3, 1.8, 1.8), 0.8) * white, srgb((1, 1, 1)))
        # upper lid: skin coming down over the eye
        lid_line = eye_y - eh + 2 * eh * lids * 0.6
        cv.paint(white * smooth(Y - lid_line, 1.0), tinted(skin * 0.9, hsh))
        cv.paint(smooth(np.abs(Y - lid_line) - 1.3, 0.8) * smooth(ellipse_sdf(X, Y, ex, eye_y, ew + 1, eh + 1), 1.0),
                 srgb((0.05, 0.03, 0.02)))
        # brows: (inner raise, outer raise)
        bi, bo = p.get('brows', (0, 0))
        inner = (ex - side * ew * 0.9, eye_y - 22 - bi * 40)
        outer = (ex + side * ew * 1.1, eye_y - 22 - bo * 40)
        thick = 4.2 if not female else 3.0
        cv.paint(smooth(seg_sdf(X, Y, inner[0], inner[1], outer[0], outer[1], thick), 1.0), hair * 0.9)
    # nose
    nose = p.get('nose', 1.0)
    nx_ = fx - yaw * 10
    cv.paint(smooth(seg_sdf(X, Y, nx_ + 2, eye_y + 6, nx_ - 4 * nose, eye_y + 34 * nose, 2.2), 2) * 0.35, skin * 0.55)
    cv.paint(smooth(ellipse_sdf(X, Y, nx_, eye_y + 38 * nose, 12 * nose, 7), 2) * 0.3, skin * 0.6)
    cv.paint(smooth(ellipse_sdf(X, Y, nx_ - 2, eye_y + 33 * nose, 5 * nose, 4), 2) * 0.35, np.clip(skin * 1.25, 0, 1))
    # mouth: positive = smile
    m = p.get('mouth', 0.0) * 900
    my = hy + 62 + (4 if female else 0)
    mx0, mx1 = fx - 22 - yaw * 4, fx + 22 - yaw * 8
    pts = []
    for i in range(9):
        u = i / 8
        x_ = mx0 + (mx1 - mx0) * u
        y_ = my - m * 0.6 * (1 - (2 * u - 1) ** 2) * -1
        pts.append((x_, y_))
    lip = srgb((p['skin'][0] * 0.75, p['skin'][1] * 0.42, p['skin'][2] * 0.42))
    if female:
        cv.paint(smooth(ellipse_sdf(X, Y, (mx0 + mx1) / 2, my + 4, 18, 6), 1.2) * 0.8, srgb((0.45, 0.1, 0.1)))
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        cv.paint(smooth(seg_sdf(X, Y, ax, ay, bx, by, 2.0), 1.0), lip * 0.6)
    if p.get('beard') == 'moustache':
        cv.paint(smooth(poly_sdf(X, Y, [(mx0 - 6, my - 2), (fx - yaw * 6, my - 14), (mx1 + 6, my - 2), (fx - yaw * 6, my - 6)]), 2), hair)

    # ---- hair and hats ----
    cut = p.get('haircut', 'none')
    hatk = p.get('hat')
    top = hy - hh
    hsh2, hrim2 = shade_ellipsoid(hx - 20, hy - 60, hw * 1.2, hh, base=0.55)
    hcol = tinted(hair, hsh2, hrim2, rimk=0.3)
    strands = 0.85 + 0.15 * np.sin((X * 0.9 + Y * 0.25) + hash2(np.floor(X / 6), 0, 1) * 6)
    hcol = hcol * strands[..., None]
    def hair_paint(cov):
        cv.paint(np.clip(cov, 0, 1), hcol)
    cap = smooth(ellipse_sdf(X, Y, hx, hy - 8, hw * 1.03, hh * 0.98), 1.2) * smooth(Y - (hy - hh * 0.32), 3)
    if cut in ('buzz',):
        hair_paint(cap * smooth(Y - (hy - hh * 0.42), 2) * (0.85 if not p.get('coily') else 0.95))
    elif cut == 'messy':
        tufts = 6 * np.sin(X * 0.18) + 5 * np.sin(X * 0.41 + 1)
        hair_paint(smooth(ellipse_sdf(X, Y, hx, hy - 14, hw * 1.08, hh * 0.98), 1.2) * smooth(Y - (hy - hh * 0.25 + tufts), 2))
        for i in range(7):
            ax = hx - hw * 0.8 + i * hw * 0.27
            hair_paint(smooth(seg_sdf(X, Y, ax, top + 30, ax + 14, top + 62 + (i % 3) * 8, 9), 1.5))
    elif cut in ('parting', 'slick', 'quiff'):
        hair_paint(cap * smooth(Y - (hy - hh * 0.38), 2))
        if cut == 'parting':
            hair_paint(smooth(ellipse_sdf(X, Y, hx + 20, top + 34, hw * 0.75, 30), 1.2))
            cv.paint(smooth(seg_sdf(X, Y, hx - 30, top + 8, hx - 34, top + 40, 1.4), 0.8), hair * 0.5)
        if cut == 'slick':
            cv.paint(smooth(ellipse_sdf(X, Y, hx - 20, top + 24, 40, 10), 6) * cap * 0.4, srgb((0.9, 0.92, 1)))
        if cut == 'quiff':
            hair_paint(smooth(ellipse_sdf(X, Y, hx - 10, top + 6, hw * 0.62, 34), 1.2))
    elif cut in ('bob', 'waves', 'perm', 'curls', 'ponytail'):
        if cut == 'ponytail':
            hair_paint(smooth(ellipse_sdf(X, Y, hx + hw * 0.9, hy - 20, 30, 70), 1.2) * smooth(X - hx - hw * 0.4, 3) * 0.95)
        big = {'bob': (1.16, 1.02, 0.36), 'waves': (1.14, 0.98, 0.15), 'perm': (1.24, 1.0, 0.18),
               'curls': (1.32, 1.12, 0.62), 'ponytail': (1.05, 0.97, -0.1)}[cut]
        back = smooth(ellipse_sdf(X, Y, hx, hy - 4, hw * big[0], hh * big[1]), 1.2) * smooth(Y - (hy + hh * big[2]), 3)
        if cut in ('perm', 'curls', 'waves'):
            n = {'perm': 0.11, 'curls': 0.08, 'waves': 0.07}[cut]
            bumps = 0.5 + 0.5 * np.sin(X * n * 3.1) * np.sin(Y * n * 2.7)
            back = back * (0.85 + 0.15 * bumps)
        # hair behind the face first, then the face shows through, then the fringe
        behind = back * (1 - hcov)
        hair_paint(behind)
        fringe = cap * smooth(Y - (hy - hh * (0.5 if cut != 'bob' else 0.35)), 2)
        if cut == 'bob':
            fringe = np.maximum(fringe, smooth(rrect_sdf(X, Y, hx - 6, top + 40, hw * 0.95, 30, 16), 1.2))
        hair_paint(fringe)
        if cut in ('curls', 'perm'):
            for i in range(14):
                ang = math.pi * (1.05 + i / 13 * 0.9)
                cxp = hx + math.cos(ang) * hw * 1.0; cyp = hy - 4 + math.sin(ang) * hh * 0.98
                hair_paint(smooth(ellipse_sdf(X, Y, cxp, cyp, 20, 20), 1.2))
            if cut == 'curls':
                for side in (-1, 1):
                    for k in range(4):
                        hair_paint(smooth(ellipse_sdf(X, Y, hx + side * hw * 1.12, hy + 10 + k * 28, 22, 18), 1.2) * (1 - hcov * 0.85))
    if p.get('pencil'):
        cv.paint(smooth(seg_sdf(X, Y, hx - hw * 1.2, hy - 40, hx - hw * 0.65, hy - 6, 4), 1), srgb((0.9, 0.6, 0.05)))
    if hatk == 'skullcap':
        cv.paint(smooth(ellipse_sdf(X, Y, hx, hy - 30, hw * 1.04, hh * 0.92), 1.2) * smooth(Y - (hy - hh * 0.48), 1.5),
                 tinted(srgb((0.86, 0.85, 0.82)), hsh2))
    if hatk == 'beanie':
        cv.paint(smooth(ellipse_sdf(X, Y, hx, hy - 34, hw * 1.08, hh * 0.98), 1.2) * smooth(Y - (hy - hh * 0.4), 1.5),
                 tinted(srgb((0.03, 0.05, 0.09)) * (0.9 + 0.1 * np.sin(X * 0.8))[..., None], hsh2))
        cv.paint(smooth(rrect_sdf(X, Y, hx, hy - hh * 0.46, hw * 1.08, 14, 8), 1.2), tinted(srgb((0.04, 0.06, 0.1)), hsh2))
    if hatk == 'hardhat':
        cv.paint(smooth(ellipse_sdf(X, Y, hx, hy - hh * 0.5, hw * 1.12, hh * 0.72), 1.2) * smooth(Y - (hy - hh * 0.5), 1.5),
                 tinted(srgb((0.95, 0.82, 0.05)), hsh2, hrim2))
        cv.paint(smooth(rrect_sdf(X, Y, hx - 8, hy - hh * 0.5, hw * 1.3, 7, 5), 1.0), tinted(srgb((0.9, 0.75, 0.04)), hsh2))
        cv.paint(smooth(seg_sdf(X, Y, hx, hy - hh * 1.2, hx, hy - hh * 0.6, 6), 1.0), tinted(srgb((0.98, 0.88, 0.1)), hsh2))
    if p.get('glasses'):
        for side in (-1, 1):
            ex = fx + side * sep + yaw * 3 * side
            cv.paint(smooth(np.abs(rrect_sdf(X, Y, ex, eye_y + 1, 22, 15, 7)) - 2.2, 0.9), srgb((0.06, 0.05, 0.05)))
            cv.paint(smooth(rrect_sdf(X, Y, ex - 4, eye_y - 4, 10, 4, 3), 2) * 0.25, srgb((1, 1, 1)))
        cv.paint(smooth(seg_sdf(X, Y, fx - sep + 22, eye_y - 2, fx + sep - 22, eye_y - 2, 2), 0.9), srgb((0.06, 0.05, 0.05)))
        if p.get('pearls'):   # glasses on a chain
            cv.paint(smooth(seg_sdf(X, Y, fx + sep + 22, eye_y, hx + hw * 0.9, hy + 120, 1.2), 0.8), srgb((0.8, 0.7, 0.4)))
    phone = p.get('phone')
    if phone == 'mobile':
        px_, py_ = hx + hw * 1.05, hy + 10
        cv.paint(smooth(rrect_sdf(X, Y, px_, py_, 13, 34, 5), 1.0), srgb((0.05, 0.05, 0.06)))
        cv.paint(smooth(ellipse_sdf(X, Y, px_ + 4, py_ + 60, 22, 30), 1.2), tinted(skin, hsh))
    if phone == 'receiver':
        px_, py_ = hx + hw * 1.06, hy + 12
        cv.paint(smooth(seg_sdf(X, Y, px_ - 4, py_ - 40, px_ + 6, py_ + 50, 12), 1.0), srgb((0.6, 0.55, 0.45)))
        cv.paint(smooth(ellipse_sdf(X, Y, px_ + 10, py_ + 74, 22, 28), 1.2), tinted(skin, hsh))
    return cv

def finish(cv):
    rgb = cv.rgb / np.maximum(cv.a[..., None], 1e-5)
    img = np.dstack([np.clip(rgb, 0, 1) * 255, cv.a * 255]).astype(np.uint8)
    im = Image.fromarray(img, 'RGBA')
    return im.resize((512, 512), Image.LANCZOS)

if __name__ == '__main__':
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    only = sys.argv[3].split(',') if len(sys.argv) > 3 else list(PEOPLE)
    for pid in only:
        im = finish(portrait(pid, PEOPLE[pid], FACE_SHAPES[pid]))
        im.save(os.path.join(out, 'Portrait_' + pid + '.png'), optimize=True)
        print('wrote', pid)
