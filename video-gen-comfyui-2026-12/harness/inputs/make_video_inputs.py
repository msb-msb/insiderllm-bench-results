"""Make the video-gen pre-reg's three fixed inputs (G4 "Inputs", D7) from the image-gen lock's CC0 photo.

Source: Wikimedia Commons, "Fisherman pulling a seine net through the surf at El Manglillo Bay, Margarita Island,
Venezuela", by Wilfredor, own work, CC0 1.0.
  file: https://upload.wikimedia.org/wikipedia/commons/4/4a/Fisherman_pulling_a_seine_net_through_the_surf_at_El_Manglillo_Bay%2C_Margarita_Island%2C_Venezuela.jpg
  4288 x 2848, Commons sha1 dc96a2efe9b46a7f85af814d690e2fae5208db05 (checked below).

Each output: centre crop to the target aspect (largest box of that aspect inside the photo), Lanczos resize, RGB PNG.
  vid-in-1280x704.png  V1 / V1-P / V1-Q8 / V1-8G (TI2V-5B, 1280x704)
  vid-in-832x480.png   V2 / V4 (A14B, 832x480) and V5 (FramePack picks its own bucket from it)
  vid-in-768x512.png   V3 (LTX-2.5, 768x512)
CPU only:  python make_video_inputs.py source.jpg outdir
"""
import hashlib, sys
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
sha1 = hashlib.sha1(open(src, "rb").read()).hexdigest()
assert sha1 == "dc96a2efe9b46a7f85af814d690e2fae5208db05", sha1
im = Image.open(src).convert("RGB")
W, H = im.size
for tw, th in ((1280, 704), (832, 480), (768, 512)):
    if W * th > H * tw:          # photo wider than target: full height, crop width
        ch, cw = H, round(H * tw / th)
    else:
        cw, ch = W, round(W * th / tw)
    x0, y0 = (W - cw) // 2, (H - ch) // 2
    o = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((tw, th), Image.LANCZOS)
    p = f"{out}/vid-in-{tw}x{th}.png"
    o.save(p)
    print(p, (x0, y0, cw, ch), hashlib.sha256(open(p, "rb").read()).hexdigest())
