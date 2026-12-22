import os
STATIC = os.environ.get("STATIC") == "1"
rows = [("user", "rajbaibhav1910"), ("name", "Raj Baibhav"), ("now", "B.Tech CSE at LPU"),
 ("focus", "Cloud, DevOps"), ("stack", "AWS, Docker, Terraform, Python"), ("also", "GitHub Actions, Linux"),
 ("ships", "SmartGram-Pro, VeriWrite"), ("breaks", "Chaos Engineering Simulator"), ("soon", "SakshyaVerify")]
KEY, VAL, ACC = "#ff8a3d", "#c9d1d9", "#5fd0b0"
H = 96 + len(rows) * 30
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 490 {H}" width="490" height="{H}" role="img" aria-label="Raj Baibhav info card"><style>text{{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:15px}}.l{{opacity:{1 if STATIC else 0};animation:f .5s ease-out forwards}}@keyframes f{{from{{opacity:0;transform:translateX(-10px)}}to{{opacity:1;transform:none}}}}@media (prefers-reduced-motion:reduce){{.l{{animation:none;opacity:1}}}}</style><rect width="490" height="{H}" rx="14" fill="#0d1117"/><rect width="490" height="34" rx="14" fill="#161b22"/><circle cx="22" cy="17" r="6" fill="#ff5f56"/><circle cx="42" cy="17" r="6" fill="#ffbd2e"/><circle cx="62" cy="17" r="6" fill="#27c93f"/><text x="245" y="22" fill="#8b949e" text-anchor="middle" style="font-size:12px">raj@github: ~</text>']
o.append(f'<text class="l" x="24" y="68" fill="{ACC}" style="animation-delay:.1s">$ neofetch</text>')
for i, (k, v) in enumerate(rows):
    y = 100 + i * 30
    o.append(f'<text class="l" x="24" y="{y}" style="animation-delay:{.4+i*.18:.2f}s"><tspan fill="{KEY}" font-weight="700">{k}</tspan><tspan fill="#8b949e" x="100">:</tspan><tspan fill="{VAL}" x="116">{v}</tspan></text>')
o.append('</svg>'); open("info-card.svg", "w").write("".join(o))
