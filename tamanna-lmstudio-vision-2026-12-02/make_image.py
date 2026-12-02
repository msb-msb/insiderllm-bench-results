# Record-only helper: draws the test receipt image used for the vision run.
from PIL import Image, ImageDraw, ImageFont
W, H = 640, 420
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)
fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
lines = [("HARBOUR HARDWARE", fb), ("Receipt #4471   2026-11-28", f), ("", f),
         ("Wood screws (box of 200)   $7.49", f), ("Hinge, brass x2            $11.80", f),
         ("Sandpaper pack             $4.25", f), ("", f), ("TOTAL                      $23.54", fb)]
y = 30
for text, font in lines:
    d.text((40, y), text, fill="black", font=font); y += 45
img.save("receipt.png")
print(img.size)
