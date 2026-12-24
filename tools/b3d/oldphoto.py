"""The old photograph for Part 3: Maa with young Abhishek, and a boy with his face standing behind. b=True: the boy looks into the camera."""
from sets import *
def make(out, b=False):
    reset(); setup(600, 760, 24)
    m = empty((-1.25, 1.0, .9)); H = Head(m, MAAS, False, groom="maa", base=dict(fem=1., jaw=.9, nose=.86, W=1.05, up=.50, lo=.34, smile=.55, brow=.3), h=.024); saree(H.off); Body(m, "#7d1420")
    v, f, _, _ = uvsphere(.06, 20, 14); bd = meshobj(v * (1, .3, 1), f, mat("bindi", srgb("#b00c14"), rough=.6), None, H.off); p = np.array([[0, -1.2, .42]]); q = hp(H.par)
    for _ in range(12): p[:, 1] += sd(0, q, p) * .9
    bd.location = p[0]
    a = empty((.95, -.6, -.9)); a.scale = (.74,) * 3; A = Head(a, SKIN, seed=1, base=dict(smile=.6, up=.66, lo=.46), h=.024); Body(a, "#3c6aa8"); A.turn(-.08, .02); A.look(0, 0)
    c = empty((2.55, 2.4, -.35)); c.scale = (.70,) * 3; C = Head(c, SKIN, black=b, seed=1, base=dict(smile=1.1 if b else 0., W=1.3 if b else 1., up=.66, lo=.46), h=.024); Body(c, "#3c6aa8")
    C.turn(-.25 if b else .25, -.06 if b else .02, .12 if b else 0); C.look(-.2 if b else .3, 0); C.skin.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb("#a7a49f"), 1)
    box((-14, 7, -14), (14, 7.4, 14), mat("wall", srgb("#9b8b6e"), rough=.9, noise=.4)); box((-14, -10, -6.2), (14, 8, -5.9), mat("fl", srgb("#6a5a48"), rough=.8))
    light("AREA", (-3, -9, 3), 1500, (1, .95, .86), 4, (0, 0, 0)); light("AREA", (5, -5, 4), 300, (1, .9, .8), 3, (0, 0, 0)); camera((0, -13.5, .2), (0, 0, -.6), 52); shoot(out)
def age(src, out):
    import cv2; im = cv2.imread(src).astype(np.float32) / 255; g = im.mean(2, keepdims=True); sep = np.concatenate([g * .78, g * .92, g * 1.08], 2) * .9 + .06; sep = np.clip(sep * .85 + im * .15, 0, 1)
    r = np.random.default_rng(3); h, w = g.shape[:2]; n = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.2)[..., None] * .05; sep += n
    yy, xx = np.mgrid[0:h, 0:w]; vg = 1 - .5 * (((xx / w - .5) * 1.4) ** 2 + ((yy / h - .5) * 1.2) ** 2); sep *= vg[..., None]
    for _ in range(10):
        x0, y0 = r.integers(0, w), r.integers(0, h)
        if 300 < x0 < 600: continue
        cv2.line(sep, (int(x0), int(y0)), (int(x0 + r.normal(0, 40)), int(y0 + r.normal(0, 90))), (.75, .75, .72), 1, cv2.LINE_AA)
    sep = np.clip(sep, 0, 1); out_ = np.full((h + 80, w + 80, 3), (.86, .90, .92), np.float32); out_[40:-40, 40:-40] = sep; cv2.imwrite(out, (out_ * 255).astype(np.uint8))
if __name__ == "__main__":
    age("/tmp/op_a_raw.png", "/tmp/oldphoto_a.png"); age("/tmp/op_b_raw.png", "/tmp/oldphoto_b.png")
