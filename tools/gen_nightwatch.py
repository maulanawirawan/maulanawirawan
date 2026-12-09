"""Generate assets/nightwatch-{dark,light}.svg: a line-art night desk scene.

Signals scroll in on the monitor, the noise is struck out, and one row turns
gold as PROVEN. Pure SVG + CSS animation, so it renders in a GitHub README.
Run: python tools/gen_nightwatch.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

THEMES = {
    "dark": dict(bg="#0d1117", line="#8b949e", faint="#30363d", text="#e6edf3",
                 dim="#6e7681", gold="#d4b06a"),
    "light": dict(bg="#ffffff", line="#57606a", faint="#d0d7de", text="#1f2328",
                  dim="#8c959f", gold="#9a7434"),
}

CYCLE = 12  # seconds for one triage loop

ROWS = [  # (text, proven)
    ("sig 0412  ssh   weak kex offered", False),
    ("sig 0413  http  missing header", False),
    ("sig 0414  tls   self-signed cert", False),
    ("sig 0415  wp    pending users exposed", True),
    ("sig 0416  dns   wildcard record", False),
]

# skyline: (x, width, height) inside the window, bottom at y=230
BUILDINGS = [(736, 34, 70), (774, 22, 104), (800, 40, 58), (846, 26, 122),
             (876, 44, 84), (958, 30, 96), (994, 22, 64), (1086, 36, 110),
             (1126, 26, 74)]
LIGHTS = [(748, 176), (758, 196), (784, 142), (784, 170), (814, 190),
          (856, 128), (856, 160), (890, 164), (904, 186), (968, 150),
          (978, 176), (1000, 188), (1098, 140), (1112, 172), (1134, 182)]
STARS = [(760, 54), (842, 46), (980, 70), (1010, 52), (1120, 62), (1148, 40)]


def svg(t):
    rows = []
    for i, (txt, proven) in enumerate(ROWS):
        y = 104 + i * 16
        delay = i * 0.9
        if proven:
            rows.append(f'''
  <g class="row proven" style="animation-delay:{delay}s">
    <rect x="222" y="{y-9}" width="316" height="13" rx="2" class="hl" style="animation-delay:{delay}s"/>
    <text x="230" y="{y}" textLength="{6.3*len(txt):.0f}" lengthAdjust="spacing" class="mono rowtxt" style="animation-delay:{delay}s">{txt}</text>
    <text x="532" y="{y}" text-anchor="end" class="mono tag" style="animation-delay:{delay}s">PROVEN</text>
  </g>''')
        else:
            w = 6.3 * len(txt)
            rows.append(f'''
  <g class="row noise" style="animation-delay:{delay}s">
    <text x="230" y="{y}" textLength="{w:.0f}" lengthAdjust="spacing" class="mono rowtxt">{txt}</text>
    <line x1="228" y1="{y-4}" x2="{232+w:.0f}" y2="{y-4}" class="strike" style="animation-delay:{delay}s"/>
  </g>''')

    buildings = "\n".join(
        f'  <rect x="{x}" y="{230-h}" width="{w}" height="{h}" class="bld"/>' for x, w, h in BUILDINGS)
    lights = "\n".join(
        f'  <rect x="{x}" y="{y}" width="3" height="3" class="win" '
        f'style="animation-duration:{4 + (i * 7) % 5}s;animation-delay:{(i * 1.3) % 4:.1f}s"/>'
        for i, (x, y) in enumerate(LIGHTS))
    stars = "\n".join(
        f'  <circle cx="{x}" cy="{y}" r="1.2" class="star" style="animation-delay:{i * 0.7:.1f}s"/>'
        for i, (x, y) in enumerate(STARS))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="1200" height="300" viewBox="0 0 1200 300" role="img" aria-labelledby="nwt nwd">
  <title id="nwt">Night watch</title>
  <desc id="nwd">Line drawing of a person at a desk at night with the Jakarta skyline and Monas in the window. On the monitor, signals arrive, the noise is struck out and one finding turns gold as proven.</desc>
  <style>
    .s{{fill:none;stroke:{t['line']};stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}}
    .f{{fill:none;stroke:{t['faint']};stroke-width:1.5;stroke-linecap:round}}
    .occ{{fill:{t['bg']};stroke:{t['line']};stroke-width:1.5;stroke-linejoin:round}}
    .bld{{fill:none;stroke:{t['faint']};stroke-width:1.5}}
    .gold{{fill:none;stroke:{t['gold']};stroke-width:1.5;stroke-linecap:round}}
    .mono{{white-space:pre;font:500 11px 'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace}}
    .eyebrow{{font:500 12px 'Inter','SF Pro Text','Segoe UI',Helvetica,Arial,sans-serif;letter-spacing:4px;fill:{t['dim']}}}
    .head{{fill:{t['dim']}}}
    .rowtxt{{fill:{t['text']}}}
    .tag{{fill:{t['gold']};letter-spacing:1.5px;opacity:1}}
    .hl{{fill:none;stroke:{t['gold']};stroke-width:1;opacity:1}}
    .strike{{stroke:{t['dim']};stroke-width:1.2}}
    .win{{fill:{t['gold']};opacity:.85}}
    .star{{fill:{t['line']};opacity:.7}}

    .row{{animation:rowin {CYCLE}s infinite both}}
    .noise .rowtxt{{animation:fade {CYCLE}s infinite both;animation-delay:inherit}}
    .strike{{stroke-dasharray:320;stroke-dashoffset:0;animation:strike {CYCLE}s infinite both}}
    .proven .rowtxt{{animation:goldtxt {CYCLE}s infinite both}}
    .tag,.hl{{animation:mark {CYCLE}s infinite both}}
    .win{{animation-name:blink;animation-iteration-count:infinite;animation-timing-function:steps(1)}}
    .star{{animation:twinkle 5s infinite ease-in-out}}
    .flame{{transform-box:fill-box;transform-origin:50% 100%;animation:flicker 2.4s infinite ease-in-out}}
    .steam{{animation:steam 4s infinite ease-in-out}}
    .steam2{{animation-delay:2s}}
    .cursor{{fill:{t['gold']};animation:cur 1.1s infinite steps(1)}}

    @keyframes rowin{{0%{{opacity:0}}4%{{opacity:1}}88%{{opacity:1}}94%,100%{{opacity:0}}}}
    @keyframes fade{{0%,48%{{fill:{t['text']}}}56%,100%{{fill:{t['dim']}}}}}
    @keyframes strike{{0%,48%{{stroke-dashoffset:320}}58%,100%{{stroke-dashoffset:0}}}}
    @keyframes goldtxt{{0%,58%{{fill:{t['text']}}}64%,100%{{fill:{t['gold']}}}}}
    @keyframes mark{{0%,58%{{opacity:0}}64%,100%{{opacity:1}}}}
    @keyframes blink{{0%{{opacity:.85}}70%{{opacity:.15}}}}
    @keyframes twinkle{{0%,100%{{opacity:.7}}50%{{opacity:.15}}}}
    @keyframes flicker{{0%,100%{{transform:scaleY(1)}}50%{{transform:scaleY(.8)}}}}
    @keyframes steam{{0%{{opacity:0;transform:translateY(4px)}}30%{{opacity:.8}}100%{{opacity:0;transform:translateY(-10px)}}}}
    @keyframes cur{{0%{{opacity:1}}50%{{opacity:0}}}}
    @media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
  </style>

  <!-- floor -->
  <line x1="0" y1="290" x2="1200" y2="290" class="f"/>

  <!-- window with Jakarta skyline -->
  <rect x="720" y="30" width="440" height="200" rx="3" class="s"/>
{stars}
  <circle cx="884" cy="62" r="13" class="gold"/>
  <circle cx="890" cy="57" r="12" fill="{t['bg']}"/>
{buildings}
  <!-- Monas -->
  <path d="M1014 230 L1022 214 L1064 214 L1072 230" class="s"/>
  <path d="M1034 214 L1037 108 L1049 108 L1052 214" class="s"/>
  <path d="M1033 108 L1053 108 L1049 100 L1037 100 Z" class="s"/>
  <path d="M1043 99 C1036 90 1043 84 1043 76 C1050 86 1050 92 1043 99 Z" class="gold flame"/>
{lights}
  <line x1="940" y1="30" x2="940" y2="230" class="s"/>
  <line x1="712" y1="230" x2="1168" y2="230" class="s"/>

  <!-- desk -->
  <line x1="120" y1="226" x2="660" y2="226" class="s"/>
  <line x1="140" y1="226" x2="140" y2="290" class="s"/>
  <line x1="640" y1="226" x2="640" y2="290" class="s"/>

  <!-- mug -->
  <path d="M588 206 L590 226 L608 226 L610 206 Z" class="s"/>
  <path d="M610 211 C619 211 619 221 609 221" class="s"/>
  <path d="M595 200 C591 194 599 190 595 184" class="f steam"/>
  <path d="M603 200 C599 194 607 190 603 184" class="f steam steam2"/>

  <!-- monitor -->
  <rect x="206" y="62" width="348" height="150" rx="6" class="s"/>
  <line x1="380" y1="212" x2="380" y2="226" class="s"/>
  <text x="230" y="84" class="mono head">triage · 03:12 WIB</text>
  <text x="532" y="84" text-anchor="end" class="mono head">noise in · proof out</text>
  <line x1="222" y1="91" x2="538" y2="91" class="f"/>
{''.join(rows)}
  <rect x="230" y="186" width="7" height="2" class="cursor"/>

  <!-- person, seen from behind -->
  <path d="M318 290 C318 248 340 232 380 230 C420 232 442 248 442 290" class="occ"/>
  <circle cx="380" cy="206" r="24" class="occ"/>
  <path d="M357 200 C360 184 372 179 382 180 C394 181 404 189 404 203" class="s"/>

  <!-- caption -->
  <text x="0" y="22" class="eyebrow">NIGHT WATCH</text>
</svg>
'''


def main():
    for name, t in THEMES.items():
        out = ROOT / "assets" / f"nightwatch-{name}.svg"
        out.write_text(svg(t), encoding="utf-8", newline="\n")
        print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
