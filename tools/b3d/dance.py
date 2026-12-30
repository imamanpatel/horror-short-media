"""Mocap dancers for Blender (CMU BVH, no-restriction licence). Each dancer has its own clock: the BVH action is
evaluated by hand per dancer, the root is held on its spot (drift removed, spins kept) and turned to face -y.
Bodies are capsules on the bones plus a lib Head on the neck, so they match the Aakhri Insaan look."""
import bpy, addon_utils, math, numpy as np
from mathutils import Vector, Matrix, Euler
from lib import *
addon_utils.enable("io_anim_bvh", default_set=True)
MOC = "/home/claude/mocap/"; MF = 120.
def capsule(L, r0, r1, n=20, m=10):
    """Along +y from 0 to L, radius r0 -> r1, round ends. Quads only (poles are zero-radius rings)."""
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rings = [(-r0 * math.cos(a), r0 * math.sin(a)) for a in np.linspace(0, math.pi / 2, m // 2 + 1)][:-1] + [(L * k, r0 + (r1 - r0) * k) for k in np.linspace(0, 1, m)] + [(L + r1 * math.sin(a), r1 * math.cos(a)) for a in np.linspace(0, math.pi / 2, m // 2 + 1)][1:]
    V = np.array([(r * math.cos(a), y, r * math.sin(a)) for y, r in rings for a in th], np.float32); R = len(rings)
    i, j = np.meshgrid(np.arange(R - 1), np.arange(n), indexing="ij"); a_ = i * n + j; b_ = i * n + (j + 1) % n
    return V, np.stack([a_, a_ + n, b_ + n, b_], -1).reshape(-1, 4).astype(np.int32)
def ellip(rx, ry, rz, cy=0.):
    v, f, _, _ = uvsphere(1., 32, 20); v = v * (rx, ry, rz); v[:, 1] += cy; return v.astype(np.float32), f
class Dancer:
    def __init__(s, clip, c0, c1, x, y, S=.30, speed=1., phase=0., face=0., still=None, sway=.35, start=None):
        s.start = start   # one-shot clip: frame c0 plays at reel time `start`, then it holds the last frame
        before = set(bpy.data.objects)
        bpy.ops.import_anim.bvh(filepath=MOC + clip + ".bvh", global_scale=1., frame_start=1, use_fps_scale=False, update_scene_fps=False, update_scene_duration=False, rotate_mode="NATIVE", axis_forward="-Z", axis_up="Y")
        s.a = [o for o in bpy.data.objects if o not in before and o.type == "ARMATURE"][0]; s.a.show_in_front = False
        s.act = s.a.animation_data.action; s.a.animation_data.action = None
        try: fcs = list(s.act.fcurves)
        except AttributeError: fcs = [fc for ly in s.act.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]   # Blender 4.4+ layered actions
        s.fc = [(fc, fc.data_path, fc.array_index) for fc in fcs]
        s.c0, s.c1, s.x, s.y, s.S, s.speed, s.phase, s.face, s.still, s.sway = c0, min(c1, s.act.frame_range[1] - 1), x, y, S, speed, phase, face, still, sway
        s.a.scale = (S, S, S); B = s.a.data.bones; s.hipM = B["Hips"].matrix_local.copy()
        s.hl = (B["RightUpLeg"].head_local - B["LeftUpLeg"].head_local); s.hl_h = s.hipM.to_3x3().inverted() @ s.hl
        s.rm = s.a.pose.bones["Hips"].rotation_mode
        fr = np.arange(s.c0, s.c1, 2.); P = np.array([s._root(f) for f in fr]); ang = np.unwrap(P[:, 2])
        k = int(2.0 * MF / 2); ker = np.ones(k) / k; pad = lambda a: np.convolve(np.pad(a, k, mode="edge"), ker, "same")[k:-k]
        ks = int(.6 * MF / 2); kers = np.ones(ks) / ks; pads = lambda a: np.convolve(np.pad(a, ks, mode="edge"), kers, "same")[ks:-ks]
        s.fr, s.sx, s.sy, s.sa = fr, pad(P[:, 0]) * sway + pads(P[:, 0]) * (1 - sway), pad(P[:, 1]) * sway + pads(P[:, 1]) * (1 - sway), pad(ang)
        s.parts = []
    def _eval(s, f):
        vals = {}
        for fc, dp, i in s.fc: vals.setdefault(dp, [0, 0, 0, 0])[i] = fc.evaluate(f)
        return vals
    def _root(s, f):
        v = s._eval(f); loc = Vector(v.get('pose.bones["Hips"].location', [0, 0, 0])[:3]); rot = Euler(v.get('pose.bones["Hips"].rotation_euler', [0, 0, 0])[:3], s.rm)
        h = s.hipM.translation + s.hipM.to_3x3() @ loc; R = s.hipM.to_3x3() @ rot.to_matrix(); d = R @ s.hl_h; return (h.x, h.y, math.atan2(d.y, d.x))
    def frame(s, t):
        if s.still is not None: return s.still
        if s.start is not None: return max(s.c0, min(s.c1 - 2, s.c0 + (t - s.start) * MF * s.speed))
        L = s.c1 - s.c0 - 2; return s.c0 + ((s.phase * MF + t * MF * s.speed) % L)
    def at(s, t, extra_yaw=0., lean=0.):
        f = s.frame(t); v = s._eval(f); pb = s.a.pose.bones
        for dp, val in v.items():
            name = dp.split('"')[1]; attr = dp.split(".")[-1]
            if name not in pb: continue
            if attr == "location": pb[name].location = val[:3]
            elif attr == "rotation_euler": pb[name].rotation_euler = val[:3]
            elif attr == "rotation_quaternion": pb[name].rotation_quaternion = val[:4]
        sx, sy, sa = (np.interp(f, s.fr, a) for a in (s.sx, s.sy, s.sa))
        yaw = math.pi - sa + s.face + extra_yaw; Rz = Matrix.Rotation(yaw, 3, "Z")
        off = Rz @ Vector((sx, sy, 0)) * s.S; lx, ly = lean if isinstance(lean, tuple) else (lean, 0.); s.a.rotation_euler = (lx, ly, yaw); s.a.location = (s.x - off.x, s.y - off.y, 0)
    # ---- body
    def attach(s, bone, v, f, m, col=None, at_tail=False):
        """mesh v,f is in the bone's rest frame (y along the bone, 0 = head)."""
        o = meshobj(v, f, m, col, None); o.parent = s.a; o.parent_type = "BONE"; o.parent_bone = bone
        bl = s.a.data.bones[bone]; o.matrix_parent_inverse = Matrix.Translation((0, -bl.length, 0))   # bone parenting sits at the tail: move back to the head
        s.parts.append(o); return o
    def limbs(s, cloth, skin, legm=None, shoe=None, scale=1., arms=True, legs=True, revfeet=False):
        if revfeet:      # a chudail: the feet point backwards (heel in front)
            s.limbs(cloth, skin, legm, shoe, scale, arms, legs=False)
            for sd_ in ("Left", "Right"):
                for b in (sd_ + "UpLeg", sd_ + "Leg"):
                    if b in s.a.data.bones: L = s.a.data.bones[b].length; s.attach(b, *capsule(max(L, .2), (1.45 if "Up" in b else 1.05) * scale, (1.1 if "Up" in b else .8) * scale), legm or cloth)
                b = sd_ + "Foot"
                if b in s.a.data.bones:
                    L = s.a.data.bones[b].length * 1.5; v, f = capsule(L, .75 * scale, .5 * scale); v[:, 1] = -v[:, 1]; s.attach(b, v, f, shoe or skin)
                    for k in range(5): tv, tf = capsule(.5, .17 * scale, .15 * scale, 8, 5); tv[:, 1] = -tv[:, 1] - L + .2; tv[:, 0] += (k - 2) * .3 * scale; s.attach(b, tv, tf, shoe or skin)
            return
        R = {"LeftUpLeg": (1.45, 1.1), "LeftLeg": (1.05, .8), "LeftFoot": (.75, .7), "LeftToeBase": (.6, .45), "LeftArm": (.85, .7), "LeftForeArm": (.7, .55), "LeftHand": (.55, .5),
             "LeftShoulder": (1.0, .95), "Neck": (.85, .85)}
        for b in list(R):
            if b.startswith("Left"): R["Right" + b[4:]] = R[b]
        for b, (r0, r1) in R.items():
            if b not in s.a.data.bones: continue
            if not arms and ("Arm" in b or "Hand" in b): continue
            if not legs and ("Leg" in b or "Foot" in b or "Toe" in b): continue
            m = skin if ("Hand" in b or "Neck" in b or "ForeArm" in b) else (shoe if ("Foot" in b or "Toe" in b) and shoe else (legm if "Leg" in b and legm else cloth))
            L = s.a.data.bones[b].length; s.attach(b, *capsule(max(L, .2), r0 * scale, r1 * scale), m)
    def torso(s, m, w=2.5, d=.72, hm=None, top=1.18, waist=.9):
        """One tapered body from the hips to the shoulders (d = depth as a fraction of width)."""
        L = sum(s.a.data.bones[b].length for b in ("LowerBack", "Spine", "Spine1")) * top; v, f = capsule(L, w * waist, w * 1.12, 28, 14); v[:, 2] *= d
        s.attach("LowerBack", v, f, m); v, f = ellip(w * 1.0, 1.7, w * d * 1.05, -.2); s.attach("Hips", v, f, hm or m)
    def hroot(s, k=2.3):
        """An empty on the Head bone, oriented like a lib Head: x right, -y forward, z up; pivot at the neck joint."""
        bl = s.a.data.bones["Head"]; e = empty((0, 0, 0)); e.parent = s.a; e.parent_type = "BONE"; e.parent_bone = "Head"; e.matrix_parent_inverse = Matrix.Translation((0, -bl.length, 0))
        Mb = bl.matrix_local.to_3x3(); fwd = Vector((0, 0, 1)).cross(s.hl).normalized(); up = Mb.col[1].normalized(); x = up.cross(fwd).normalized(); fw = x.cross(up)
        L3 = Mb.inverted() @ Matrix((x, -fw, up)).transposed(); e.matrix_basis = L3.to_4x4() @ Matrix.Scale(k, 4)
        e.location = L3 @ (Vector((0, -.15, 1.1)) * k) - Vector((0, .55, 0)); s.hroot = e; return e
    def head(s, pal, groom="boy", base=None, seed=1, black=False, k=2.3, n=9000):
        s.H = Head(s.hroot if isinstance(s.hroot, bpy.types.Object) else s.mkroot(k), pal, black=black, groom=groom, seed=seed, base=base, h=.03, n=n); return s.H
    def mkroot(s, k): return Dancer.hroot(s, k)
