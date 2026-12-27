"""Render shots to PNG frames at 15 fps, resumable: python3 render3d.py <outdir> [shot ...]. Phone shots also get a screen matte and the screen's corners."""
import sys, json, os; from shots import *
if os.environ.get('SHOTMOD'): __import__(os.environ['SHOTMOD'])
from bpy_extras.object_utils import world_to_camera_view as wcv
FPS, SPP, SC = int(os.environ.get('R3D_FPS', 15)), 4, float(os.environ.get('R3D_SC', 1.125))   # phone shots at half rate: only the slow drift is 3D
def main(out, names):
    for n in names:
        FPS_ = FPS / 2 if n in ('hook2', 'selfie2', 'msg2', 'twist2', 'pov', 'pov2') else FPS; a, b = next((s[1], s[2]) for s in SHOTS if s[0] == n); d = f"{out}/{n}"; os.makedirs(d, exist_ok=True); N = math.ceil((b - a) * FPS_ - 1e-6) + 1; todo = [i for i in range(N) if not os.path.exists(f"{d}/{i:04d}.png")]
        if n == "cta": todo = [i for i in todo if i < 30]    # a two-second loop is enough under the end text
        if not todo: continue
        _, _, bd, an = prep(n, SPP, SC); s = bpy.context.scene; pov_ = getattr(bd, "pov", False); cor = json.load(open(d + "/corners.json")) if os.path.exists(d + "/corners.json") else {}; t0 = time.time()
        for i in todo:
            an(a + i / FPS_); bpy.context.view_layer.update(); shoot("/tmp/_r_%s.png" % n); 
            if pov_:
                cor[str(i)] = [[c.x, 1 - c.y] for c in (wcv(s, s.camera, bd.scr.matrix_world @ v.co) for v in bd.scr.data.vertices)]; json.dump(cor, open(d + "/corners.json", "w"))
                em = [o for o in s.objects if o.type == "LIGHT" or (o.type == "MESH" and o is not bd.scr and any(m and m.name.split(".")[0] in ("sky", "moon") for m in o.data.materials))]; wb = s.world.node_tree.nodes["Background"].inputs[1]; sc = bd.scr.data.materials[0].node_tree.nodes["Principled BSDF"].inputs; keep = (tuple(sc["Emission Color"].default_value), sc["Emission Strength"].default_value, s.cycles.samples, s.view_settings.view_transform, s.view_settings.look, s.cycles.max_bounces, sc["Specular IOR Level"].default_value)
                for o in em: o.hide_render = True
                wb.default_value = 0; sc["Emission Color"].default_value = (1, 1, 1, 1); sc["Emission Strength"].default_value = 1; s.cycles.samples = 12; s.cycles.use_denoising = False; s.view_settings.look = "None"; s.view_settings.view_transform = "Raw"; s.cycles.max_bounces = 0; shoot(f"{d}/m{i:04d}.png")
                for o in em: o.hide_render = False
                wb.default_value = 1; sc["Emission Color"].default_value, sc["Emission Strength"].default_value, s.cycles.samples = keep[:3]; s.view_settings.view_transform = keep[3]; s.view_settings.look = keep[4]; s.cycles.max_bounces = keep[5]; s.cycles.use_denoising = True
            os.replace("/tmp/_r_%s.png" % n, f"{d}/{i:04d}.png")
        print("DONE", n, len(todo), "frames", round((time.time() - t0) / len(todo), 1), "s each", flush=True)
if __name__ == "__main__": main(sys.argv[1], sys.argv[2:] or [s[0] for s in SHOTS])
