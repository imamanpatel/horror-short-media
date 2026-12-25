"""Aakhri Insaan: the shots are written on a 50 s draft clock; these anchors map it onto the real voices. N(draft) -> reel time, O(reel) -> draft time."""
import numpy as np, timing
P, Q, G, END = timing.load("aakhri_insaan"); m = lambda g: (g[0] + g[1]) / 2
A = [(0, 0), (3.6, m(G[0][-2])), (5.4, m(G[0][-1])), (7.0, P[1] - .06), (9.4, P[2] - .06), (12.6, P[3] - .06), (13.6, P[4] - .08), (17.8, P[5] - .1), (19.4, G[5][2][0] - .15), (20.0, m(G[5][2])), (20.15, G[5][3][1]), (22.4, P[6] - .1), (25.4, P[7] - .1),
     (28.3, G[7][-1][1]), (29.6, P[8] - .15), (32.0, P[9] - .06), (35.6, P[10] - .1), (37.0, P[10] + .9), (38.0, G[10][1][1]), (41.0, P[11] - .1), (45.2, G[11][3][0] if len(G[11]) > 6 else P[11] + .40 * (Q[11] - P[11])), (47.6, P[11] + .745 * (Q[11] - P[11])), (47.75, P[11] + .80 * (Q[11] - P[11])), (50.0, P[12] - .1), (50.0 + END - P[12] + .1, END)]
_o, _n = np.array(A, float).T; assert (np.diff(_n) > 0).all(), _n
N = lambda o: float(np.interp(o, _o, _n)); O = lambda n: float(np.interp(n, _n, _o))
