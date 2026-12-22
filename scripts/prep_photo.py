import sys, cv2, numpy as np
from PIL import Image
from rembg import remove, new_session
src = sys.argv[1]
im = Image.open(src).convert("RGB")
cut = remove(im, session=new_session("u2net_human_seg"))                      # RGBA, background removed
a = np.array(cut)
alpha = a[..., 3:4] / 255.0
g = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2GRAY)
g = (255 * (g / 255.0) ** 1.9).astype(np.uint8)          # darken mid-tones so skin gets glyphs
g = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(6, 6)).apply(g)
out = (g * alpha[..., 0] + 255 * (1 - alpha[..., 0])).astype(np.uint8)   # subject on pure white
Image.fromarray(out).save("source-prepped.png")
