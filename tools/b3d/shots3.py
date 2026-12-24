"""Voice Note Part 3 in 3D. Shot times come from series/voicenote3/voice/timing.json (phrase starts P[k], ends Q[k])."""
import sys, os, json
from shots import *
from shots import S as SS
TJ = json.load(open(ROOT + "/series/voicenote3/voice/timing.json")); PH = [c for s in TJ["ids"] for c in TJ["cue"][s]]; P = [c[1] for c in PH]; Q = [c[2] for c in PH]; END3 = TJ["end"]
def nomat():
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith("mat"): o.hide_render = True
def card(parent=None, tex="/tmp/oldphoto_a.png"):
    m = bpy.data.materials.new("op"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; tx = N.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(tex); b = N["Principled BSDF"]; K.new(tx.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .75; b.inputs["Specular IOR Level"].default_value = .15
    nu, nv = 24, 30; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"); w, h = 3.4, 4.2; z = .02 + .10 * (u - .5) ** 2 + .05 * v ** 3
    P_ = np.stack([(u - .5) * w, (v - .5) * h, z], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing="ij"); a = i * nv + j; f = np.stack([a, a + nv, a + nv + 1, a + 1], -1).reshape(-1, 4).astype(np.int32)
    o = meshobj(P_, f, m, None, parent); uv = o.data.uv_layers.new(); lu = []
    for poly in o.data.polygons:
        for li in poly.loop_indices: k = o.data.loops[li].vertex_index; lu += [k // nv / (nu - 1), k % nv / (nv - 1)]
    uv.data.foreach_set("uv", lu); return o, tx
def frost(parent=None):
    m = bpy.data.materials.new("frost"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (.75, .86, 1., 1); b.inputs["Roughness"].default_value = .15; b.inputs["Emission Color"].default_value = (.45, .62, 1., 1); b.inputs["Emission Strength"].default_value = 1.4
    co = N.new("ShaderNodeTexCoord"); x = N.new("ShaderNodeTexVoronoi"); x.inputs["Scale"].default_value = 9; K.new(co.outputs["Object"], x.inputs["Vector"]); r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .0; r.inputs["From Max"].default_value = .45; r.inputs["To Min"].default_value = .95; r.inputs["To Max"].default_value = .15; K.new(x.outputs[0], r.inputs[0]); K.new(r.outputs[0], b.inputs["Alpha"])
    v, f, _, _ = uvsphere(1., 48, 24); v = v[:, [0, 2, 1]] * (1, 1, .01); o = meshobj(v, f, m, None, parent); o.location = (0, -.2, .012); return o
def photoM():   # Maa's garlanded photo, eyes gone black, the diyas guttering
    R = photoset("/tmp/maa_dead.png")
    def an(t):
        for i, (fo, li) in enumerate(R["fl"]): fl = .8 + .3 * nz(t, i + 3, 9); li.data.energy = 150 * fl; s = max(.05, min(1.2, fl)); fo.scale = (1, 1, s); fo.rotation_euler = (.12 * nz(t, i, 6), .16 * nz(t, i + 5, 7), 0)
        k = SS(0, P[1], t); hand_cam((.4 - .4 * k, mix(-10.5, -6.8, k), -.1), (0, .7, mix(-.4, .25, k)), t, 44, 3.2, (0, .7, 0), .03)
    return an
def feet():     # the door from inside; her feet in the line of light
    R = doorset(); R["feet"].location = (0, 0, 0)
    def an(t): k = SS(P[1], P[2], t); hand_cam((2.4 - 1.2 * k, mix(-24, -17, k), mix(6.2, 3.4, k)), (0, 0, mix(9, 5.6, k)), t, 36, None, None, .07)
    return an
def gap():      # floor level: the light flickers, frost creeps in under the door
    R = doorset(); light("AREA", (2.5, -6, 1.6), 55, (.55, .7, 1.), 1., (0, 1, .3)); fr = frost(); cold = light("AREA", (0, 3.0, .5), 0, (.55, .72, 1.), 6., (0, -3, 0), sizey=.8)
    def an(t):
        f = 1 - .7 * max(math.exp(-((t - P[3] - a) / .05) ** 2) for a in (.1, .3, .38)); R["back"].data.energy = 15000 * f; R["back2"].data.energy = 1500 * f; g = SS(P[3] + .3, Q[3] + .3, t); fr.scale = (.3 + 5.2 * g, .1 + 2.6 * g, 1); fr.location = (0, -.2 - 1.3 * g, .012); cold.data.energy = 900 * g
        k = SS(P[2], Q[3], t); hand_cam((2.0 - 1.0 * k, mix(-8.2, -6.2, k), .95), (.1, -.6 * g, mix(.95, .7, k)), t, 40, 3.2, (0, .2, .3), .04)
    return an
def face(fear=1., tear=False):
    def b():
        bedroom(); A = Abhi(); L1 = phonelight(110, (.5, -2.7, -2.2)); light("AREA", (4, 4, 3), 560, (.5, .68, 1.), 2., (0, 0, 0)); light("AREA", (-5, -5, -1.5), 120, (.55, .7, 1.), 1.6, (0, 0, -.2))
        def an(t): t0 = b.t0; e = SS(t0, t0 + .8, t); A.pose(t, yaw=-.08, pitch=.10 - .08 * e, look=(-.12 + .1 * nz(t, 3, 4), mix(-.25, .02, e)), fear=fear, op=.12 + .14 * e + .06 * abs(nz(t, 6, 7)), tremble=1.8, bl=blink(t, t0 + .25)); A.r.location = (A.r.location[0], 0, A.r.location[2] + .025 * math.sin(t * 9.5)); hand_cam((-.4, mix(-7.8, -6.6, SS(t0, t0 + 2.5, t)), .05), (-.02, 0, -.18), t, 64, 2.6, (0, -.95, 0), .035, 3)
        return an
    return b
def slide():    # the photo slides in under the door
    R = doorset(); light("AREA", (2.5, -6, 1.6), 70, (.55, .7, 1.), 1., (0, 1, .3)); c, _ = card(); nomat()
    def an(t): k = SS(P[8] + .9, Q[8] + .2, t); c.location = (.4, mix(2.6, -2.6, k), 0); c.rotation_euler = (0, 0, .12 * k - .05); f = 1 - .5 * math.exp(-((t - P[8] - .7) / .08) ** 2); R["back"].data.energy = 15000 * f; hand_cam((1.4, -9.0 + .8 * SS(P[8], Q[8], t), 1.5), (.3, -1.0, .2), t, 40, 3.0, (.4, -1.5, .1), .04)
    return an
def photoC(swap=False):   # top-down on the photo on the floor
    def b():
        R = doorset(); R["feet"].location = (0, 0, 0); c, tx = card(); nomat(); c.location = (.4, -2.6, 0); c.rotation_euler = (0, 0, .07); B = bpy.data.images.load("/tmp/oldphoto_b.png"); A = tx.image; l = light("AREA", (.4, -3.5, 5.5), 60, (.6, .75, 1.), 2., (.4, -2.6, 0))
        def an(t):
            CH = (1.47, -2.42, .05)
            if swap: on = t > P[12] + .15 and not (P[12] + .15 < t < P[12] + .3); tx.image = B if on else A; k = SS(P[12], Q[12] + .4, t); tg = CH; cam = Vector((CH[0], CH[1] - .42, mix(1.7, 1.05, k)))
            else: k = SS(P[9], Q[9], t); j = SS(P[9] + .45 * (Q[9] - P[9]), Q[9], t); tg = (mix(.4, CH[0], j), mix(-2.6, CH[1], j), 0); cam = Vector((tg[0], tg[1] - mix(.9, .45, k), mix(6.0, 2.2, k)))
            hand_cam(tuple(cam), tg, t, 46, 3.5, tg, .025, 1.5)
        return an
    return b
SHOTS3 = [("photoM", 0., P[1]), ("feet", P[1], P[2]), ("gap", P[2], P[4]), ("abhi", P[4], P[4] + 1.5), ("pov", P[4] + 1.5, P[8]), ("slide", P[8], P[9]), ("photoC", P[9], P[10]), ("abhi2", P[10], P[11]), ("pov2", P[11], P[12]), ("child", P[12], Q[12] + .35)]
B3 = dict(photoM=photoM, feet=feet, gap=gap, abhi=face(.9), pov=pov(.05, 5, 1.), slide=slide, photoC=photoC(), abhi2=face(1.), pov2=pov(-.04, 6, 1.2), child=photoC(True))
import shots as _s; _s.SHOTS[:] = [(n, a, b, B3[n]) for n, a, b in SHOTS3]
