#!/usr/bin/env python3
"""
Render animated profile card SVGs into cards/ for rajbaibhav1910.

Every card is a standalone SVG shown through <img> on GitHub, so it uses only
what GitHub allows: inline CSS animations, SMIL, and subset WOFF fonts embedded
as base64 data URIs (no <script>, no external requests). Every animation has a
prefers-reduced-motion fallback, and row spacing is baked into the SVGs.

Usage:
  python scripts/render_readme_cards.py --preview   # hero + SmartGram-Pro only
  python scripts/render_readme_cards.py             # full card set (added next)
"""
import argparse
import base64
import os
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "cards")
FONTS = os.path.join(ROOT, "fonts")

# ---- Palette (matched to existing raj-ascii.svg, info-card.svg, heatmap) ----
BG = "#0d1117"
BG_ELEV = "#121821"
BG_SUBTLE = "#161b22"
BORDER = "#262c36"
RULE = "#1f2630"
INK = "#f0f6fc"
INK_BODY = "#c9d1d9"
MUTED = "#8b949e"
FAINT = "#484f58"

AMBER = "#ff8a3d"   # Primary identity / Cloud (matches info-card.svg keys)
TEAL = "#5fd0b0"    # DevOps / SmartGram-Pro (matches info-card.svg prompt)
BLUE = "#58a6ff"    # TypeScript / VeriWrite
GREEN = "#39d353"   # Activity / CI status (matches contrib-heatmap.svg)
PY_BLUE = "#3572a5" # GitHub language color for Python

W = 880
GAP = 12
BOTTOM = 12
TILE_W = W / 3 - 8  # 285.333px; three cards + two 12px gaps = 880px

SANS = "Geist, system-ui, -apple-system, sans-serif"
MONO = "'Geist Mono', ui-monospace, SFMono-Regular, Menlo, monospace"

FONT_FILES = {
    "sans": ("Geist", "normal", 400, "geist-400.woff"),
    "sans-b": ("Geist", "normal", 600, "geist-600.woff"),
    "mono": ("Geist Mono", "normal", 400, "geistmono-400.woff"),
}

BASE_CSS = """
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.32}}
@keyframes nudgeup{0%,100%{transform:none}50%{transform:translate(2.5px,-2.5px)}}
@keyframes sheen{0%{transform:translateX(-280px) skewX(-20deg)}24%,100%{transform:translateX(440px) skewX(-20deg)}}
@keyframes flow{from{stroke-dashoffset:18}to{stroke-dashoffset:0}}
.r{opacity:0;animation:rise .75s cubic-bezier(.2,.7,.2,1) both;transform-box:fill-box}
.f{opacity:0;animation:fade .8s ease-out both}
.live{animation:pulse 2s ease-in-out infinite}
.nu{transform-box:fill-box;animation:nudgeup 2s ease-in-out infinite}
.sh{animation:sheen 6.5s ease-in-out infinite}
.fl{stroke-dasharray:4 5;animation:flow 1.4s linear infinite}
@media (prefers-reduced-motion: reduce){
  .r,.f,.live,.nu,.fl{animation:none!important;opacity:1!important;transform:none!important}
  .sh,.pkt{display:none}
}
"""


def font_face(keys):
    out = []
    for k in keys:
        fam, style, weight, fn = FONT_FILES[k]
        with open(os.path.join(FONTS, fn), "rb") as fp:
            b64 = base64.b64encode(fp.read()).decode("ascii")
        out.append(
            f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};"
            f"src:url(data:font/woff;base64,{b64}) format('woff')}}"
        )
    return "".join(out)


def svg_wrap(w, h, body, fonts, label, left=0, right=0, bottom=BOTTOM):
    if left:
        body = f'<g transform="translate({left:.3f} 0)">{body}</g>'
    total_w = w + left + right
    total_h = h + bottom
    css = font_face(fonts) + BASE_CSS
    if os.environ.get("STATIC") == "1":
        css += (
            ".r,.f,.live,.nu,.fl{animation:none!important;opacity:1!important;transform:none!important}"
            ".sh,.pkt{display:none}"
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w:.3f}" height="{total_h}" '
        f'viewBox="0 0 {total_w:.3f} {total_h}" role="img" aria-label="{escape(label)}">'
        f"<title>{escape(label)}</title><style>{css}</style>{body}</svg>"
    )


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as fp:
        fp.write(content)
    size_bytes = len(content.encode("utf-8"))
    print(f"wrote cards/{name} ({size_bytes / 1024:.1f} KB)")
    if size_bytes > 150 * 1024:
        raise ValueError(f"cards/{name} exceeds 150 KB ({size_bytes} bytes)")


def d(sec):
    return f'style="animation-delay:{sec:.2f}s"'


def mono_chip_row(items, x0, y0, max_w, font_size=11.5, pad_x=10, h=24, gap_x=7, gap_y=7,
                  bg=BG_SUBTLE, border=BORDER, fg=INK_BODY, delay=0.5):
    """Render wrapped monospace pills without overlap using conservative char advance."""
    char_w = font_size * 0.62
    x, y = x0, y0
    parts = []
    for i, label in enumerate(items):
        cw = round(len(label) * char_w + pad_x * 2, 1)
        if x > x0 and x + cw > x0 + max_w:
            x = x0
            y += h + gap_y
        parts.append(
            f'<g class="f" {d(delay + i * 0.06)}>'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{h}" rx="6" '
            f'fill="{bg}" stroke="{border}" stroke-width="1"/>'
            f'<text x="{x + cw / 2:.1f}" y="{y + h * 0.67:.1f}" text-anchor="middle" '
            f'font-family="{MONO}" font-size="{font_size}" fill="{fg}">{escape(label)}</text>'
            f"</g>"
        )
        x += cw + gap_x
    return "".join(parts)


# ---- 1 · Hero Card -----------------------------------------------------------
def hero():
    h = 344
    tools = ["AWS", "Docker", "Terraform", "Python", "GitHub Actions", "Linux"]

    # Subtle dot matrix across right edge behind the pipeline panel
    dots = []
    for row in range(10):
        for col in range(12):
            cx = 524 + col * 30
            cy = 28 + row * 32
            if cx < W - 20:
                dots.append(f'<circle cx="{cx}" cy="{cy}" r="1" fill="{FAINT}" opacity="0.38"/>')

    # Right-side Cloud & DevOps pipeline mini-panel (reuses user's real stack only)
    px, py, pw, ph = 566, 40, 272, 264
    nodes = [
        ("01", "SOURCE", "Python  ·  TS  ·  YAML", AMBER, 0.35),
        ("02", "CI / CD", "GitHub Actions", TEAL, 0.50),
        ("03", "RUNTIME", "Docker  ·  AWS  ·  Terraform", GREEN, 0.65),
    ]
    node_svg = []
    nx, nw, nh = px + 18, pw - 36, 52
    for idx, (num, title, sub, acc, delay) in enumerate(nodes):
        ny = py + 48 + idx * 66
        node_svg.append(
            f'<g class="r" {d(delay)}>'
            f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="8" '
            f'fill="{BG}" stroke="{BORDER}" stroke-width="1"/>'
            f'<rect x="{nx}" y="{ny + 12}" width="3" height="{nh - 24}" rx="1.5" fill="{acc}"/>'
            f'<text x="{nx + 16}" y="{ny + 22}" font-family="{MONO}" font-size="11" '
            f'letter-spacing="1" fill="{MUTED}">{escape(num)}  {escape(title)}</text>'
            f'<text x="{nx + 16}" y="{ny + 40}" font-family="{MONO}" font-size="11.5" '
            f'fill="{INK}">{escape(sub)}</text>'
            f"</g>"
        )
        if idx < len(nodes) - 1:
            lx = nx + nw / 2
            y1 = ny + nh
            y2 = ny + 66
            node_svg.append(
                f'<line class="fl" x1="{lx}" y1="{y1}" x2="{lx}" y2="{y2}" '
                f'stroke="{FAINT}" stroke-width="1.3"/>'
                f'<circle class="pkt" cx="{lx}" cy="{y1}" r="2.5" fill="{acc}">'
                f'<animate attributeName="cy" values="{y1};{y2}" dur="1.6s" '
                f'begin="{0.8 + idx * 0.45:.2f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;1;1;0" dur="1.6s" '
                f'begin="{0.8 + idx * 0.45:.2f}s" repeatCount="indefinite"/>'
                f"</circle>"
            )

    body = f"""
<defs>
  <clipPath id="hero-clip"><rect width="{W}" height="{h}" rx="14"/></clipPath>
  <radialGradient id="amber-glow" cx="12%" cy="18%" r="55%">
    <stop offset="0" stop-color="{AMBER}" stop-opacity="0.11"/>
    <stop offset="1" stop-color="{BG}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="teal-glow" cx="88%" cy="82%" r="48%">
    <stop offset="0" stop-color="{TEAL}" stop-opacity="0.08"/>
    <stop offset="1" stop-color="{BG}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="name-shine" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="540" y2="0">
    <stop offset="0" stop-color="{INK}"/>
    <stop offset=".40" stop-color="{INK}"/>
    <stop offset=".50" stop-color="{AMBER}"/>
    <stop offset=".60" stop-color="{INK}"/>
    <stop offset="1" stop-color="{INK}"/>
    <animateTransform attributeName="gradientTransform" type="translate"
      values="-520 0;560 0;560 0" keyTimes="0;.42;1" dur="7s" begin="1.4s" repeatCount="indefinite"/>
  </linearGradient>
</defs>
<g clip-path="url(#hero-clip)">
  <rect width="{W}" height="{h}" fill="{BG}"/>
  <rect width="{W}" height="{h}" fill="url(#amber-glow)"/>
  <rect width="{W}" height="{h}" fill="url(#teal-glow)"/>
  {''.join(dots)}
  <rect x="0" y="0" width="{W}" height="3" fill="{AMBER}" opacity="0.85"/>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="14" fill="none" stroke="{BORDER}" stroke-width="1"/>

<g class="f" {d(0.05)}>
  <rect class="live" x="44" y="50" width="8" height="8" rx="2" fill="{AMBER}"/>
  <text x="61" y="58.5" font-family="{MONO}" font-size="12.5" letter-spacing="1.1" fill="{MUTED}">B.TECH CSE AT LPU  ·  CLOUD &amp; DEVOPS</text>
</g>

<text class="r" {d(0.15)} x="42" y="144" font-family="{SANS}" font-weight="600" font-size="72" letter-spacing="-2.4" fill="{INK}">Raj <tspan fill="url(#name-shine)">Baibhav</tspan></text>

<g class="r" {d(0.32)}>
  <text x="44" y="188" font-family="{SANS}" font-size="18.5" fill="{INK_BODY}">Building cloud-native web apps, resilience</text>
  <text x="44" y="216" font-family="{SANS}" font-size="18.5" fill="{INK_BODY}">simulators, and CI/CD pipelines on AWS.</text>
</g>

{mono_chip_row(tools, 44, 246, 488, font_size=11.5, pad_x=10, h=25, gap_x=7, gap_y=7, delay=0.45)}

<g class="f" {d(0.75)}>
  <text x="44" y="310" font-family="{MONO}" font-size="12.5" fill="{MUTED}">github.com/rajbaibhav1910</text>
  <text class="nu" x="252" y="310" font-family="{MONO}" font-size="13" fill="{AMBER}">&#8599;</text>
</g>

<g class="f" {d(0.25)}>
  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="12" fill="{BG_ELEV}" stroke="{BORDER}" stroke-width="1"/>
  <rect x="{px}" y="{py}" width="{pw}" height="32" rx="12" fill="{BG_SUBTLE}"/>
  <rect x="{px}" y="{py + 20}" width="{pw}" height="12" fill="{BG_SUBTLE}"/>
  <line x1="{px}" y1="{py + 32}" x2="{px + pw}" y2="{py + 32}" stroke="{BORDER}" stroke-width="1"/>
  <circle cx="{px + 18}" cy="{py + 16}" r="4.5" fill="#ff5f56"/>
  <circle cx="{px + 33}" cy="{py + 16}" r="4.5" fill="#ffbd2e"/>
  <circle cx="{px + 48}" cy="{py + 16}" r="4.5" fill="#27c93f"/>
  <text x="{px + pw / 2 + 12}" y="{py + 20}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{MUTED}">workflow.yml</text>
  {''.join(node_svg)}
  <g class="f" {d(0.85)}>
    <circle class="live" cx="{px + 24}" cy="{py + ph - 17}" r="3.5" fill="{GREEN}"/>
    <text x="{px + 36}" y="{py + ph - 13}" font-family="{MONO}" font-size="11" fill="{MUTED}">build  ·  test  ·  deploy</text>
  </g>
</g>
"""
    write(
        "hero.svg",
        svg_wrap(
            W,
            h,
            body,
            ["sans", "sans-b", "mono"],
            "Raj Baibhav. B.Tech CSE at LPU, Cloud and DevOps. Building cloud-native web apps, resilience simulators, and CI/CD pipelines on AWS.",
        ),
    )


# ---- 2 · Project Card --------------------------------------------------------
def repo_card(idx, name, tag, desc_lines, stack, lang, lang_color, accent, right_meta, delay=0.25):
    h = 248
    # Bake exact 12px gutter across 3 columns: pos 0 -> (0,8), pos 1 -> (4,4), pos 2 -> (8,0)
    left = 4 * idx
    right = 8 - 4 * idx
    desc_svg = "".join(
        f'<text x="22" y="{98 + i * 19}" font-family="{SANS}" font-size="13.5" fill="{INK_BODY}">{escape(line)}</text>'
        for i, line in enumerate(desc_lines)
    )
    body = f"""
<defs>
  <clipPath id="rc-{idx}"><rect width="{TILE_W:.3f}" height="{h}" rx="14"/></clipPath>
  <linearGradient id="gl-{idx}" x1="0" x2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/>
    <stop offset=".5" stop-color="#fff" stop-opacity=".07"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
</defs>
<g clip-path="url(#rc-{idx})">
  <rect width="{TILE_W:.3f}" height="{h}" fill="{BG}"/>
  <rect width="{TILE_W:.3f}" height="3" fill="{accent}" opacity="0.9"/>
  <rect class="sh" style="animation-delay:{delay + 1.2:.2f}s" x="0" y="-20" width="84" height="{h + 40}" fill="url(#gl-{idx})" transform="translate(-280 0)"/>
</g>
<rect x="0.5" y="0.5" width="{TILE_W - 1:.3f}" height="{h - 1}" rx="14" fill="none" stroke="{BORDER}" stroke-width="1"/>

<g class="r" {d(delay)}>
  <rect x="22" y="29" width="7" height="7" rx="2" fill="{accent}"/>
  <text x="36" y="36.5" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{MUTED}">{escape(tag)}</text>
  <text class="nu" x="{TILE_W - 22:.1f}" y="38" text-anchor="end" font-family="{MONO}" font-size="14" fill="{accent}">&#8599;</text>

  <text x="22" y="69" font-family="{SANS}" font-weight="600" font-size="20" letter-spacing="-0.4" fill="{INK}">{escape(name)}</text>
  {desc_svg}
</g>

{mono_chip_row(stack, 22, 154, TILE_W - 44, font_size=10.5, pad_x=7, h=20, gap_x=5, gap_y=5, delay=delay + 0.18)}

<g class="f" {d(delay + 0.3)}>
  <line x1="22" y1="{h - 40}" x2="{TILE_W - 22:.1f}" y2="{h - 40}" stroke="{RULE}" stroke-width="1"/>
  <circle cx="27" cy="{h - 20}" r="4.5" fill="{lang_color}"/>
  <text x="38" y="{h - 16}" font-family="{MONO}" font-size="11.5" fill="{INK_BODY}">{escape(lang)}</text>
  <text x="{TILE_W - 22:.1f}" y="{h - 16}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{MUTED}">{escape(right_meta)}</text>
</g>
"""
    write(
        f"repo-{name.lower()}.svg",
        svg_wrap(
            TILE_W,
            h,
            body,
            ["sans", "sans-b", "mono"],
            f"{name}: {' '.join(desc_lines)} Built with {', '.join(stack)}.",
            left=left,
            right=right,
        ),
    )


def render_preview():
    hero()
    repo_card(
        idx=0,
        name="SmartGram-Pro",
        tag="PROJECT 01",
        desc_lines=[
            "Multi-tenant village governance",
            "for complaints, notices, schemes,",
            "and interactive GIS asset maps.",
        ],
        stack=["Flask", "React", "ECS Fargate", "DynamoDB", "CloudFormation"],
        lang="Python",
        lang_color=PY_BLUE,
        accent=TEAL,
        right_meta="AWS · CI/CD",
        delay=0.2,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true", help="Generate hero + one project card only")
    args = parser.parse_args()
    if args.preview:
        render_preview()
    else:
        render_preview()
