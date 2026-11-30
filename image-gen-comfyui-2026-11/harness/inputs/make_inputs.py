"""Make the image-gen lock's two fixed inputs (G5/G6) from one CC0 photo.

Source: Wikimedia Commons, "Fisherman pulling a seine net through the surf at El Manglillo Bay, Margarita Island,
Venezuela", by Wilfredor, own work, CC0 1.0 (Public Domain Dedication).
  page:   https://commons.wikimedia.org/wiki/File:Fisherman_pulling_a_seine_net_through_the_surf_at_El_Manglillo_Bay,_Margarita_Island,_Venezuela.jpg
  file:   https://upload.wikimedia.org/wikipedia/commons/4/4a/Fisherman_pulling_a_seine_net_through_the_surf_at_El_Manglillo_Bay%2C_Margarita_Island%2C_Venezuela.jpg
  4288 x 2848, Commons sha1 dc96a2efe9b46a7f85af814d690e2fae5208db05 (checked on download).

up-in-1024.png   : centre square crop (2848 x 2848), Lanczos resize to 1024 x 1024, RGB. A11's upscale input.
cn-canny-1024.png: canny edges of up-in-1024.png with kornia.filters.canny(low 0.1, high 0.32), the same function
                   and thresholds as ComfyUI's native Canny node in the bundled Z-Image Fun Union template. A3/A7b's
                   control image. White edges on black, RGB.
Run with ComfyUI's venv (torch + kornia), CPU only:  python make_inputs.py source.jpg outdir
"""
import sys, hashlib, torch, kornia, numpy as np
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
sha1 = hashlib.sha1(open(src, "rb").read()).hexdigest()
assert sha1 == "dc96a2efe9b46a7f85af814d690e2fae5208db05", sha1
im = Image.open(src).convert("RGB")
w, h = im.size
s = min(w, h)
im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((1024, 1024), Image.LANCZOS)
im.save(f"{out}/up-in-1024.png")
x = torch.from_numpy(np.asarray(im).astype(np.float32) / 255.0).permute(2, 0, 1).unsqueeze(0)
_, edges = kornia.filters.canny(x, low_threshold=0.1, high_threshold=0.32)
e = (edges[0, 0].clamp(0, 1).numpy() * 255).round().astype(np.uint8)
Image.fromarray(np.stack([e] * 3, -1)).save(f"{out}/cn-canny-1024.png")
print("ok", sha1, "edge pixels", int((e > 0).sum()))
