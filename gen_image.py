"""Generate one vertical scene image for a series, free, via Cloudflare Workers AI.

Usage:
  python3 gen_image.py series/<id>/img/<name>.png "<scene description>"

Needs env vars CF_ACCOUNT_ID and CF_API_TOKEN (token with Workers AI permission)
and network access to api.cloudflare.com. Free plan: 10,000 neurons/day
(about 60 images a day at 768x1376 with FLUX.2 klein 4B).

Model order: FLUX.2 klein 4B (true 9:16) -> FLUX.1 schnell (square, centre-cropped by render.py).
Exit code 0 = saved; 2 = not configured / unreachable (caller should fall back to Figma).
"""
import base64, json, os, sys, urllib.request, urllib.error, uuid

STYLE = ("Cinematic dark horror photo, vertical 9:16. {scene} "
         "Cold blue tones / firelight, film grain, no text, no letters, no watermark, no gore.")
API = "https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{model}"


def multipart(fields):
    b = uuid.uuid4().hex
    body = b"".join(
        f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        for k, v in fields.items()) + f"--{b}--\r\n".encode()
    return body, f"multipart/form-data; boundary={b}"


def call(model, body, ctype, token, acc):
    req = urllib.request.Request(API.format(acc=acc, model=model), data=body, method="POST",
                                 headers={"Authorization": f"Bearer {token}", "Content-Type": ctype})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.load(r)
    img = (data.get("result") or {}).get("image") or data.get("image")
    if not img:
        raise RuntimeError(f"no image in response: {str(data)[:300]}")
    return base64.b64decode(img)


def main():
    out, scene = sys.argv[1], sys.argv[2]
    acc, token = os.environ.get("CF_ACCOUNT_ID"), os.environ.get("CF_API_TOKEN")
    if not acc or not token:
        print("CF_ACCOUNT_ID / CF_API_TOKEN not set"); sys.exit(2)
    prompt = STYLE.format(scene=scene.strip())
    seed = str(int.from_bytes(os.urandom(3), "big"))
    tries = [
        ("@cf/black-forest-labs/flux-2-klein-4b",
         multipart({"prompt": prompt, "width": 768, "height": 1376, "seed": seed})),
        ("@cf/black-forest-labs/flux-1-schnell",
         (json.dumps({"prompt": prompt + " Subject centred for a tall vertical crop.",
                      "steps": 8, "seed": int(seed)}).encode(), "application/json")),
    ]
    last = None
    for model, (body, ctype) in tries:
        try:
            raw = call(model, body, ctype, token, acc)
            from PIL import Image
            import io
            os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
            Image.open(io.BytesIO(raw)).convert("RGB").save(out)
            print(f"OK {out} via {model}")
            return
        except urllib.error.HTTPError as e:
            last = f"{model}: HTTP {e.code} {e.read()[:300]!r}"
        except Exception as e:  # network blocked, timeout, bad response
            last = f"{model}: {e}"
        print("failed:", last)
    print("Cloudflare image generation unavailable:", last); sys.exit(2)


if __name__ == "__main__":
    main()
