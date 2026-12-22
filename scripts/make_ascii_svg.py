from PIL import Image
RAMP = " .`:-=+*cs#%@"
COLS, CW = 70, 5.3
im = Image.open("source-prepped.png").convert("L")
w, h = im.size
im = im.crop((0, int(h*.06), w, int(h*.06)+int(w*1.12)))      # head and shoulders
rows = round(COLS * im.size[1] / im.size[0] / 2)
im = im.resize((COLS, rows))
LH = CW * 2; W = COLS * CW; H = rows * LH + 10
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" role="img" aria-label="ASCII portrait of Raj Baibhav"><rect width="100%" height="100%" rx="14" fill="#0d1117"/><defs>']
for r in range(rows):
    out.append(f'<clipPath id="c{r}"><rect x="0" y="{r*LH+5:.1f}" width="0" height="{LH:.1f}"><animate attributeName="width" from="0" to="{W:.0f}" dur="0.5s" begin="{r*0.07:.2f}s" fill="freeze"/></rect></clipPath>')
out.append('</defs>')
for r in range(rows):
    line = "".join(RAMP[int((255 - im.getpixel((c, r))) / 256 * len(RAMP))] for c in range(COLS))
    line = line.replace("&", "&amp;").replace("<", "&lt;")
    out.append(f'<text xml:space="preserve" x="0" y="{r*LH+LH+2:.1f}" clip-path="url(#c{r})" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="{CW*1.7:.1f}" fill="#c9d1d9" textLength="{W:.0f}" lengthAdjust="spacing">{line}</text>')
out.append('</svg>')
open("raj-ascii.svg", "w").write("".join(out))
