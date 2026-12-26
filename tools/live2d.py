"""Living painting: 2.5D parallax from a MiDaS depth map plus local motion (fire licks, glowing eyes, slither, boil, breathing).
live(img_bgr, depth01, t, zoom, cx, cy, shift, par, dolly, fx) -> frame. All arrays at output size W x H."""
import numpy as np, cv2, math, functools
W, H = 1080, 1920
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
LW, LH = W // 4, H // 4; ly, lx = np.mgrid[0:LH, 0:LW].astype(np.float32)
def noise(t, sx, sy, sp, ph=0.):
    n = np.sin(lx * sx + t * sp + ph) * np.sin(ly * sy - t * sp * 1.3 + ph * 2) + .5 * np.sin((lx + ly) * sx * 1.7 + t * sp * 1.9 + ph * 3)
    return cv2.resize(n.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
@functools.lru_cache(16)
def masks(key, img_id):
    im, d = _CACHE[key]
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); h, s, v = [c.astype(np.float32) for c in cv2.split(hsv)]
    fire = ((h < 28) | (h > 170)) & (s > 90) & (v > 150)                                  # flames, embers, lava, glowing pages
    eyes = ((h < 10) | (h > 170)) & (s > 150) & (v > 170)
    fire = cv2.GaussianBlur(fire.astype(np.float32), (0, 0), 9); eyes = cv2.dilate(eyes.astype(np.uint8), np.ones((5, 5))).astype(np.float32)
    eyes = cv2.GaussianBlur(eyes, (0, 0), 4) * (cv2.GaussianBlur(eyes, (0, 0), 25) < .25)    # only small isolated red spots
    return fire, np.clip(eyes * 3, 0, 1)
_CACHE = {}
def live(key, im, d, t, z, cx, cy, sx=0., sy=0., par=(0., 0.), dolly=0., fx=()):
    _CACHE[key] = (im, d); fire, eyes = masks(key, id(im))
    dc = d - .5; zz = z * 1.08 * (1 + dolly * dc)                                                 # near things grow faster on a dolly
    xs = cx * W + (XX - W / 2 - sx - par[0] * dc) / zz; ys = cy * H + (YY - H / 2 - sy - par[1] * dc) / zz
    if fire.max() > 0 and "fire" in fx:                                                    # flames lick upward and waver
        fm = cv2.remap(fire, xs, ys, cv2.INTER_LINEAR); n1 = noise(t, .09, .05, 5.); n2 = noise(t, .05, .08, 3.5, 1.)
        ys = ys + fm * (6 * n1 + 5 * math.sin(t * 9)) ; xs = xs + fm * 4 * n2
    if "slither" in fx:                                                                     # coils ripple along themselves
        w = np.clip((d - .25) * 2.5, 0, 1); xs = xs + w * 7 * np.sin(YY * .018 - t * 3.2); ys = ys + w * 5 * np.sin(XX * .015 + t * 2.4)
    if "boil" in fx:                                                                        # oil surface bubbles
        bm = cv2.remap(fire, xs, ys, cv2.INTER_LINEAR) * (YY < H * .6) * (YY > H * .3); n = noise(t * 1.6, .25, .25, 7.)
        xs = xs + bm * 3 * n; ys = ys + bm * 3.5 * noise(t * 1.6, .22, .27, 8., 2.)
    if "breathe" in fx:                                                                     # the whole subject breathes / leans in
        k = .012 * math.sin(t * 1.4); w = np.clip((d - .35) * 2, 0, 1); xs = xs - w * k * (XX - W / 2); ys = ys - w * k * (YY - H / 2)
    if "drift" in fx:                                                                       # cloth and smoke drift
        w = 1 - np.clip(d * 1.5, 0, 1); xs = xs + w * 5 * noise(t, .03, .02, 1.2); ys = ys + w * 3 * noise(t, .02, .03, 1.)
    out = cv2.remap(im, xs, ys, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if "fire" in fx and fire.max() > 0:
        fm = cv2.remap(fire, xs, ys, cv2.INTER_LINEAR); fl = 1 + .22 * noise(t * 2, .02, .02, 9.) + .1 * math.sin(t * 23)
        out = np.clip(out.astype(np.float32) * (1 + fm[..., None] * (fl[..., None] - 1)), 0, 255).astype(np.uint8)
    if eyes.max() > 0:
        em = cv2.remap(eyes, xs, ys, cv2.INTER_LINEAR); p = .5 + .5 * math.sin(t * 3.1) ** 2
        if "blink" in fx and (t % 4.3) < .14: p = -1.
        out = np.clip(out.astype(np.float32) + em[..., None] * np.array([20, 40, 255.]) * .55 * p, 0, 255).astype(np.uint8)
    return out
