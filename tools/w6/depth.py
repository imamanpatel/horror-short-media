"""depth01(img_bgr) -> float32 HxW in 0..1, 1 = near. Depth Anything V2 small (ONNX)."""
import onnxruntime as ort, numpy as np, cv2, functools
@functools.lru_cache(1)
def sess(): return ort.InferenceSession("/home/claude/models/depth_anything_v2_vits.onnx", providers=["CPUExecutionProvider"])
def depth01(im):
    s = sess(); h, w = im.shape[:2]; x = cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2RGB), (518, 518), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255.
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = s.run(None, {s.get_inputs()[0].name: x})[0].squeeze(); d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
    d = (d - np.percentile(d, 1)) / (np.percentile(d, 99) - np.percentile(d, 1) + 1e-6); return np.clip(d, 0, 1).astype(np.float32)
if __name__ == "__main__":
    import sys
    for p in sys.argv[1:]:
        im = cv2.imread(p); d = depth01(im); cv2.imwrite(p.rsplit(".", 1)[0] + "_d.png", (d * 255).astype(np.uint8)); print(p, im.shape)
