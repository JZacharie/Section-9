#!/usr/bin/env python3
"""Génère les portraits SVG manga-cyberpunk des agents Section 9 sans image IA.

Même gabarit pour les 5 agents (visage encré, cheveux, gilet tactique, halo néon,
décor urbain bokeh, panneaux holographiques, nom lumineux) afin de rester cohérents
avec les portraits générés par IA (Tachikoma, Batou, Togusa, Saito).
"""
import random
from pathlib import Path

OUT = Path(__file__).parent / "assets"
INK = "#05080f"

HAIR = {
    "buzz": "M192 205 C186 128 222 106 256 106 C290 106 326 128 320 205 C312 168 294 150 256 148 C218 150 200 168 192 205 Z",
    "swept": "M186 220 C170 118 218 88 264 90 C316 92 342 142 324 220 C318 180 302 148 272 144 C246 158 214 168 196 222 Z",
    "spiky": "M188 214 L176 150 L202 160 L204 108 L228 132 L246 88 L262 126 L290 94 L296 134 L326 112 L322 164 L338 160 L322 214 C316 176 296 154 256 152 C216 154 196 176 188 214 Z",
    "slick": "M188 210 C182 124 226 98 264 98 C304 98 334 130 324 210 C320 168 298 138 262 134 C226 134 200 160 188 210 Z",
    "sleek": "M190 212 C184 128 224 100 260 100 C300 100 330 126 322 212 C316 172 300 146 262 142 C238 150 208 160 190 212 Z",
}

AGENTS = {
    "opencode-leclerc": dict(
        name="BORMA", sub="OPENCODE-LECLERC // SUPPLY OFFICER",
        accent="#00ff88", accent2="#00f0ff", bg="#031a12", skin="#a77b5c",
        hair="buzz", hair_fill="#1a1f1c", jacket="#0b1612",
        gear="visor", panels="cart"),
    "antigravity-pr-updater": dict(
        name="ISHIKAWA", sub="ANTIGRAVITY-PR-UPDATER // PR INTELLIGENCE",
        accent="#a855f7", accent2="#ff007f", bg="#180b2c", skin="#b48766",
        hair="swept", hair_fill="#2a2433", jacket="#120d1f",
        gear="glasses", panels="git"),
    "antigravity-dev": dict(
        name="PROTO", sub="ANTIGRAVITY-DEV // AUTONOMOUS DEVELOPER",
        accent="#ff3399", accent2="#00f0ff", bg="#2a0a1f", skin="#b88a6e",
        hair="spiky", hair_fill="#22101c", jacket="#180912",
        gear="band", panels="code"),
    "antigravity-cli": dict(
        name="ARAMAKI", sub="ANTIGRAVITY-CLI // CLI COMMANDER",
        accent="#ffb800", accent2="#ff7a00", bg="#241703", skin="#a98062",
        hair="slick", hair_fill="#d5d2c8", jacket="#16110a",
        gear="eye", panels="cli"),
    "worker-google": dict(
        name="OKONOGI", sub="WORKER-GOOGLE // GEMINI ENGINE",
        accent="#38bdf8", accent2="#a855f7", bg="#081c36", skin="#b58a6c",
        hair="sleek", hair_fill="#101826", jacket="#0a1424",
        gear="gems", panels="gemini"),
}


def bokeh(rng, accent, accent2):
    out = []
    for _ in range(46):
        x, y = rng.randint(0, 512), rng.randint(170, 430)
        r = rng.choice([1.5, 2, 2.5, 3.5, 5])
        c = rng.choice([accent, accent2, "#ffffff"])
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity="{rng.uniform(.12, .5):.2f}"/>')
    for i in range(14):
        x = 14 + i * 36 + rng.randint(-6, 6)
        h = rng.randint(50, 190)
        out.append(f'<rect x="{x}" y="{430 - h}" width="{rng.randint(18, 30)}" height="{h}" fill="{accent}" opacity="0.06"/>')
    return "\n    ".join(out)


def panel(x, y, w, h, title, accent, lines, extra=""):
    body = "".join(
        f'<line x1="{x + 10}" y1="{y + 32 + i * 12}" x2="{x + 10 + ln}" y2="{y + 32 + i * 12}" stroke="{accent}" stroke-width="2" opacity="0.8"/>'
        for i, ln in enumerate(lines))
    return (f'<g filter="url(#glow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#020609" fill-opacity="0.72" '
            f'stroke="{accent}" stroke-width="1.6"/><rect x="{x}" y="{y}" width="{w}" height="14" fill="{accent}" opacity="0.28"/>'
            f'<text x="{x + 8}" y="{y + 11}" fill="{accent}" font-family="monospace" font-size="9" font-weight="bold">{title}</text>{body}{extra}</g>')


def panels(kind, a, b):
    if kind == "cart":
        cart = (f'<path d="M{333} {120} h12 l8 26 h38 l8 -20 h-52" fill="none" stroke="{a}" stroke-width="3"/>'
                f'<circle cx="360" cy="156" r="4" fill="{a}"/><circle cx="384" cy="156" r="4" fill="{a}"/>')
        return (panel(320, 96, 128, 84, "LECLERC DRIVE", a, [70, 90, 54], cart) +
                panel(30, 120, 104, 62, "PANIER", b, [60, 82, 44]))
    if kind == "git":
        g = (f'<path d="M352 128 V168 M352 140 Q372 140 372 156" fill="none" stroke="{a}" stroke-width="2.5"/>'
             f'<circle cx="352" cy="132" r="4" fill="{b}"/><circle cx="372" cy="156" r="4" fill="{a}"/><circle cx="352" cy="166" r="4" fill="{a}"/>')
        return (panel(322, 96, 124, 84, "PR #MERGED", a, [60, 84, 44], g) +
                panel(28, 130, 110, 58, "git rebase", b, [70, 50, 80]))
    if kind == "code":
        return (panel(28, 100, 120, 86, "&lt;/&gt; BUILD OK", a, [86, 54, 74, 40]) +
                panel(330, 118, 118, 66, "TEST: PASS", b, [80, 50, 66]))
    if kind == "cli":
        t = (f'<text x="334" y="132" fill="{a}" font-family="monospace" font-size="9">$ kubectl get po</text>'
             f'<text x="334" y="148" fill="{b}" font-family="monospace" font-size="9">$ helm upgrade</text>'
             f'<text x="334" y="164" fill="{a}" font-family="monospace" font-size="9">$ agy exec _</text>')
        return panel(322, 96, 130, 84, "&gt;_ AGY CLI", a, [], t) + panel(28, 128, 104, 56, "jo3 SYNC", b, [70, 48, 62])
    star = (f'<polygon points="386,116 394,138 416,146 394,154 386,176 378,154 356,146 378,138" fill="none" stroke="{a}" stroke-width="2.5"/>'
            f'<circle cx="386" cy="146" r="5" fill="{b}"/>')
    return panel(322, 96, 128, 90, "GEMINI", a, [], star) + panel(28, 128, 110, 56, "LONG CONTEXT", b, [78, 52, 66])


def gear(kind, a, b):
    if kind == "visor":
        return (f'<path d="M204 196 H308 L300 220 H212 Z" fill="#021210" stroke="{a}" stroke-width="2.5" filter="url(#glow)"/>'
                f'<line x1="214" y1="208" x2="298" y2="208" stroke="{a}" stroke-width="3" filter="url(#glow)"/>')
    if kind == "glasses":
        return (f'<rect x="206" y="198" width="42" height="26" rx="5" fill="{a}" fill-opacity="0.2" stroke="{a}" stroke-width="2.5" filter="url(#glow)"/>'
                f'<rect x="264" y="198" width="42" height="26" rx="5" fill="{b}" fill-opacity="0.2" stroke="{b}" stroke-width="2.5" filter="url(#glow)"/>'
                f'<line x1="248" y1="208" x2="264" y2="208" stroke="{a}" stroke-width="2.5"/>'
                f'<circle cx="227" cy="211" r="4" fill="{a}"/><circle cx="285" cy="211" r="4" fill="{b}"/>')
    if kind == "band":
        return (f'<path d="M194 196 H318 L314 216 H198 Z" fill="#12060d" stroke="{b}" stroke-width="2.5" filter="url(#glow)"/>'
                f'<rect x="206" y="202" width="100" height="8" fill="{a}" filter="url(#glow)"/>')
    if kind == "eye":
        return (f'<ellipse cx="228" cy="210" rx="9" ry="6" fill="#fff" opacity="0.9"/><circle cx="228" cy="210" r="3.5" fill="{INK}"/>'
                f'<circle cx="285" cy="209" r="16" fill="#120b02" stroke="{a}" stroke-width="3" filter="url(#glow)"/>'
                f'<circle cx="285" cy="209" r="9" fill="none" stroke="{a}" stroke-width="2"/><circle cx="285" cy="209" r="3.5" fill="{a}" filter="url(#glow)"/>'
                f'<path d="M285 186 V232 M262 209 H308" stroke="{a}" stroke-width="1.4" opacity="0.8"/>'
                f'<path d="M300 150 L286 190 L292 238" fill="none" stroke="{INK}" stroke-width="2.4"/>')
    star = lambda cx: (f'<polygon points="{cx},196 {cx + 5},207 {cx + 16},211 {cx + 5},215 {cx},226 {cx - 5},215 {cx - 16},211 {cx - 5},207" '
                       f'fill="{a if cx < 256 else b}" filter="url(#glow)"/>')
    return star(228) + star(286)


def build(key, c):
    rng = random.Random(key)
    a, b = c["accent"], c["accent2"]
    n = c["name"]
    eyes = ""
    if c["gear"] not in ("eye", "gems"):
        eyes = (f'<ellipse cx="228" cy="211" rx="9" ry="5" fill="#e9eef5" opacity="0.8"/><circle cx="228" cy="211" r="3" fill="{INK}"/>'
                f'<ellipse cx="285" cy="211" rx="9" ry="5" fill="#e9eef5" opacity="0.8"/><circle cx="285" cy="211" r="3" fill="{INK}"/>')
    hatch = "".join(f'<line x1="{x}" y1="{y}" x2="{x - 8}" y2="{y + 14}"/>' for x, y in
                    [(300, 240), (306, 252), (296, 262), (210, 246), (216, 258), (226, 270), (298, 272)])
    hair_lines = "".join(
        f'<path d="M{x} 112 Q{x + rng.randint(-14, 14)} 140 {x + rng.randint(-18, 18)} {rng.randint(160, 188)}" fill="none" stroke="{INK}" stroke-width="1.4" opacity="0.6"/>'
        for x in range(206, 312, 11))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-label="{n}">
  <defs>
    <radialGradient id="bg" cx="50%" cy="38%" r="75%"><stop offset="0%" stop-color="{c["bg"]}"/><stop offset="100%" stop-color="#03060d"/></radialGradient>
    <linearGradient id="skin" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{c["skin"]}"/><stop offset="55%" stop-color="{c["skin"]}"/><stop offset="100%" stop-color="#4a3328"/></linearGradient>
    <linearGradient id="name" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#fff"/><stop offset="35%" stop-color="{a}"/><stop offset="100%" stop-color="{a}"/></linearGradient>
    <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#03060d" stop-opacity="0"/><stop offset="100%" stop-color="#03060d" stop-opacity="0.9"/></linearGradient>
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity="0.18"/></pattern>
  </defs>
  <rect width="512" height="512" fill="url(#bg)"/>
  <g>
    {bokeh(rng, a, b)}
  </g>
  {panels(c["panels"], a, b)}
  <!-- Gilet tactique -->
  <path d="M60 512 L84 396 Q112 352 188 336 L324 336 Q400 352 428 396 L452 512 Z" fill="{c["jacket"]}" stroke="{INK}" stroke-width="4"/>
  <path d="M60 512 L84 396 Q112 352 188 336" fill="none" stroke="{a}" stroke-width="3" opacity="0.9" filter="url(#glow)"/>
  <path d="M452 512 L428 396 Q400 352 324 336" fill="none" stroke="{b}" stroke-width="2" opacity="0.6"/>
  <path d="M176 340 L196 396 L256 420 L316 396 L336 340 Q300 326 256 326 Q212 326 176 340 Z" fill="#070b12" stroke="{INK}" stroke-width="3"/>
  <rect x="130" y="380" width="46" height="132" rx="8" fill="#0a0f18" stroke="{INK}" stroke-width="3"/>
  <rect x="336" y="380" width="46" height="132" rx="8" fill="#0a0f18" stroke="{INK}" stroke-width="3"/>
  <circle cx="153" cy="410" r="5" fill="{a}" opacity="0.8"/><circle cx="359" cy="410" r="5" fill="{b}" opacity="0.8"/>
  <!-- Cou + oreilles -->
  <path d="M224 296 L222 340 Q256 356 290 340 L288 296 Z" fill="url(#skin)" stroke="{INK}" stroke-width="3"/>
  <ellipse cx="194" cy="228" rx="9" ry="22" fill="{c["skin"]}" stroke="{INK}" stroke-width="3"/>
  <ellipse cx="318" cy="228" rx="9" ry="22" fill="#6a4b3a" stroke="{INK}" stroke-width="3"/>
  <!-- Visage -->
  <path d="M196 205 C196 150 226 124 256 124 C286 124 316 150 316 205 L312 262 C306 302 280 326 256 330 C232 326 206 302 200 262 Z" fill="url(#skin)" stroke="{INK}" stroke-width="4"/>
  <g stroke="{INK}" stroke-width="1.5" opacity="0.55">{hatch}</g>
  <path d="M296 150 C316 170 316 240 300 290" fill="none" stroke="{a}" stroke-width="3" opacity="0.8" filter="url(#glow)"/>
  <!-- Cheveux -->
  <path d="{HAIR[c["hair"]]}" fill="{c["hair_fill"]}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
  {hair_lines}
  <path d="{HAIR[c["hair"]]}" fill="none" stroke="{a}" stroke-width="2" opacity="0.55" stroke-dasharray="60 400" filter="url(#glow)"/>
  <!-- Sourcils, yeux, équipement -->
  <path d="M205 192 L248 196" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
  <path d="M265 196 L308 191" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
  {eyes}
  {gear(c["gear"], a, b)}
  <!-- Nez, bouche, menton -->
  <path d="M256 214 L248 258 Q256 266 266 258" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>
  <path d="M236 292 Q256 298 276 292" fill="none" stroke="{INK}" stroke-width="3.2" stroke-linecap="round"/>
  <path d="M240 308 Q256 316 272 308" fill="none" stroke="{INK}" stroke-width="1.6" opacity="0.5"/>
  <!-- Nom -->
  <rect y="372" width="512" height="140" fill="url(#fade)"/>
  <text x="256" y="474" text-anchor="middle" font-family="Orbitron, Eurostile, Arial Black, sans-serif" font-size="58" font-weight="900" letter-spacing="8" fill="url(#name)" stroke="{a}" stroke-width="1" filter="url(#glow)">{n}</text>
  <text x="256" y="498" text-anchor="middle" font-family="monospace" font-size="12" letter-spacing="2" fill="#a9bdd6">{c["sub"]}</text>
  <rect width="512" height="512" fill="url(#scan)"/>
  <rect x="2" y="2" width="508" height="508" fill="none" stroke="{a}" stroke-width="2" opacity="0.5"/>
</svg>
'''


def main():
    for key, c in AGENTS.items():
        (OUT / f"{key}.svg").write_text(build(key, c), encoding="utf-8")
        print("wrote", key)


if __name__ == "__main__":
    main()
