"""Maa's portrait for the frame: alive, and the same picture with her eyes gone dark."""
from sets import *
def make(out, dead=False):
    reset(); setup(576, 720, 28); r = empty(); par = dict(fem=1., jaw=.9, nose=.86, W=1.05, up=.50, lo=.34, smile=.6, brow=.35, knit=-.4)
    if dead: par.update(smile=1.3, W=1.35, up=.72, lo=.55)
    H = Head(r, MAAS, dead, groom="maa", base=par, h=.02); saree(H.off); Body(r, "#7d1420"); v, f, _, _ = uvsphere(.06, 20, 14); b = meshobj(v * (1, .3, 1), f, mat("bindi", srgb("#b00c14"), rough=.6), None, H.off); p = np.array([[0, -1.2, .42]]); q = hp(H.par)
    for _ in range(12): p[:, 1] += sd(0, q, p) * .9
    b.location = p[0]; light("AREA", (-3.5, -6, 2.5), 900, (1, .9, .74), 3, (0, 0, 0)); light("AREA", (4, -4, 1), 380, (1, .82, .62), 3, (0, 0, 0)); box((-12, 6, -8), (12, 6.2, 8), mat("w", srgb("#8a7650"), .9, noise=.4)); camera((0, -10, -.1), (0, 0, -.5), 78); shoot(out)
if __name__ == "__main__": make("/tmp/maa.png"); make("/tmp/maa_dead.png", True)
