"""Overlay project: hook headline, infographics and pills on a supplied 48 s halos edit (gelebeh tepi perut, version 2).

The edit's picture, cuts, voiceover and sound stay untouched; graphics are timed to the Whisper word timestamps.
Soft Kettlebell colours, reduced text scale (headline 80 px), 50% black panel backing.

    python3 tools/build.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
W, H, FPS = 1080, 1920, 60



HERO, HEAD, SUB, LABEL = 93, 75, 56, 24   # 23 Nov 2026 format (2/3 of the old scale)
CAPTION = 40
YELLOW, GREEN, PINK, RED, INK = "#FFE600", "#39FF14", "#FF3D8B", "#FF2D2D", "#0B0B0B"

# ---------------------------------------------------------------- on-screen script (captions)
# No voiceover: captions carry the spoken-style guide lines, read at ~0.32 s a word.
# Lines a graphic already writes out (titles, tips, USP, CTA) are NOT captions.
SCRIPT = []  # no caption track in this format
KEYWORDS = {"KETTLEBELL", "DADA", "KEPALA", "HAYUN", "PINGGUL", "KALORI", "TERBAKAR"}
WORD_T = 0.32


def script_groups():
    groups, n = [], 0
    for t0, line in SCRIPT:
        words = line.upper().split()
        # 2-3 words a group: 4 -> 2+2, 5 -> 3+2, 3 -> 3, 2 -> 2
        sizes = {1: [1], 2: [2], 3: [3], 4: [2, 2], 5: [3, 2], 6: [3, 3]}[len(words)]
        t, i = t0, 0
        for sz in sizes:
            g = []
            for w in words[i:i + sz]:
                dur = WORD_T + 0.02 * max(0, len(w) - 6)
                g.append({"id": f"w{n}", "text": w, "start": round(t, 3), "end": round(t + dur, 3),
                          "key": w.strip(",!?") in KEYWORDS or w in KEYWORDS, "punct": w[-1] in ",.!?"})
                t += dur
                n += 1
            t += 0.05
            groups.append(g)
            i += sz
    return groups


# ---------------------------------------------------------------- shared css
FONTS = """
@font-face { font-family: 'Anton'; src: url('assets/fonts/Anton-Regular.woff2') format('woff2'); font-weight: 400; }
@font-face { font-family: 'Montserrat'; src: url('assets/fonts/Montserrat-Variable.woff2') format('woff2'); font-weight: 100 900; }
"""

GFX_CSS = FONTS + f"""
#root {{ position: absolute; inset: 0; overflow: hidden; }}
/* Social safe area (TikTok + Reels + Shorts): y 288-1248; x 120-888 above y 840, x 120-780 below.
   Lower-band blocks are left-aligned from x 120 and at most 660 px wide; .up blocks centre in 120-888. */
.row {{ position: absolute; left: 120px; width: 660px; display: flex; justify-content: flex-start; align-items: center; gap: 22px; }}
.col {{ position: absolute; left: 120px; width: 660px; display: flex; flex-direction: column; align-items: flex-start; gap: 10px; }}
.row.up, .col.up {{ left: 120px; width: 768px; justify-content: center; align-items: center; }}
.hd {{ font-family: 'Anton', sans-serif; text-transform: uppercase; line-height: 1.02; color: #fff;
      -webkit-text-stroke: 8px {INK}; paint-order: stroke fill; letter-spacing: 1px; white-space: nowrap;
      text-shadow: 0 10px 0 rgba(0,0,0,.35); opacity: 0; }}
.hero {{ font-size: {HERO}px; }}
.head {{ font-size: {HEAD}px; }}
.sub {{ font-size: {SUB}px; -webkit-text-stroke-width: 10px; }}
.y {{ color: {YELLOW}; }} .g {{ color: {GREEN}; }} .p {{ color: {PINK}; }}
.pill {{ font-family: 'Montserrat', sans-serif; font-weight: 800; font-size: {LABEL}px; letter-spacing: 1px;
        text-transform: uppercase; color: {INK}; background: {YELLOW}; border: 5px solid {INK};
        border-radius: 999px; padding: 12px 30px; box-shadow: 0 8px 0 {INK}; white-space: nowrap;
        display: flex; align-items: center; gap: 14px; opacity: 0; }}
.pill.dark {{ background: rgba(11,11,11,.88); color: #fff; border-color: #fff; box-shadow: 0 8px 0 rgba(0,0,0,.5); }}
.pill.green {{ background: {GREEN}; }}
.pill.pink {{ background: {PINK}; color: #fff; }}
.pill.white {{ background: #fff; }}
.badge {{ width: 150px; height: 150px; border-radius: 50%; background: {PINK}; border: 8px solid {INK};
         box-shadow: 0 10px 0 {INK}; display: flex; align-items: center; justify-content: center;
         font-family: 'Anton', sans-serif; font-size: {SUB}px; color: #fff; opacity: 0; flex: none; }}
.card {{ background: rgba(11,11,11,.86); border: 5px solid #fff; border-radius: 34px; padding: 30px 38px;
        box-shadow: 0 14px 0 rgba(0,0,0,.45); opacity: 0; }}
.lbl {{ font-family: 'Montserrat', sans-serif; font-weight: 800; font-size: {LABEL}px; color: #fff;
       text-transform: uppercase; letter-spacing: 1px; white-space: nowrap; }}
svg {{ display: block; }}
"""


def scene_file(sid, start, dur, markup, script, extra_css=""):
    return f"""<template>
  <style>{GFX_CSS}{extra_css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
{markup}
  </div>
  <script>
    (function () {{
      // Times below are written in film seconds; T(x) converts to this scene's clock.
      const T0 = {start};
      const T = (x) => +(x - T0).toFixed(4);
      const END = T({start + dur:.4f});
      const tl = gsap.timeline({{ paused: true }});
      const q = (s) => "#{sid}-" + s;
{script}
      window.__timelines["{sid}"] = tl;
    }})();
  </script>
</template>
"""


# GSAP snippets (film time -> scene time through T())
def slam(sel, t, s0=1.6):
    return (f'      tl.fromTo(q("{sel}"), {{ opacity: 0, scale: {s0} }}, '
            f'{{ opacity: 1, scale: 1, duration: 0.32, ease: "expo.out" }}, T({t}));\n')


def popin(sel, t, s0=0.4, dur=0.42):
    return (f'      tl.fromTo(q("{sel}"), {{ opacity: 0, scale: {s0} }}, '
            f'{{ opacity: 1, scale: 1, duration: {dur}, ease: "back.out(2.2)" }}, T({t}));\n')


def slide(sel, t, x0=-140):
    return (f'      tl.fromTo(q("{sel}"), {{ opacity: 0, x: {x0}, filter: "blur(10px)" }}, '
            f'{{ opacity: 1, x: 0, filter: "blur(0px)", duration: 0.38, ease: "expo.out" }}, T({t}));\n')


def blurin(sel, t):
    return (f'      tl.fromTo(q("{sel}"), {{ opacity: 0, filter: "blur(14px)", y: 24 }}, '
            f'{{ opacity: 1, filter: "blur(0px)", y: 0, duration: 0.2, ease: "power4.out" }}, T({t}));\n')


def stamp(sel, t, rot=-8):
    return (f'      tl.fromTo(q("{sel}"), {{ opacity: 0, scale: 2.4, rotation: {rot - 10} }}, '
            f'{{ opacity: 1, scale: 1, rotation: {rot}, duration: 0.26, ease: "power4.out" }}, T({t}));\n')


def out(sels, t):
    lst = ", ".join(f'q("{s}")' for s in sels)
    return (f'      tl.to([{lst}], {{ opacity: 0, filter: "blur(10px)", scale: 0.92, duration: 0.16, ease: "power2.in" }}, T({t}));\n'
            f'      tl.set([{lst}], {{ opacity: 0 }}, T({t + 0.17:.3f}));\n')


CHECK_SVG = ('<svg width="54" height="54" viewBox="0 0 54 54"><circle cx="27" cy="27" r="25" fill="' + GREEN +
             '" stroke="#0B0B0B" stroke-width="4"/><path d="M15 28 l8 8 l16 -18" fill="none" stroke="#0B0B0B" '
             'stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>')
X_SVG = ('<svg width="{s}" height="{s}" viewBox="0 0 100 100"><path d="M18 18 L82 82 M82 18 L18 82" stroke="' + RED +
         '" stroke-width="16" stroke-linecap="round"/></svg>')
FLAME_SVG = ('<svg width="92" height="118" viewBox="0 0 92 118"><path d="M46 4 C58 30 86 44 84 76 C82 102 64 114 46 114 '
             'C26 114 8 100 8 76 C8 58 20 46 28 36 C30 50 36 56 42 58 C38 40 40 20 46 4 Z" fill="#FF7A00" stroke="#0B0B0B" '
             'stroke-width="6" stroke-linejoin="round"/><path d="M46 60 C54 74 66 80 64 94 C62 106 54 110 46 110 C36 110 '
             '28 104 28 94 C28 84 36 78 40 70 C42 78 46 80 48 80 C46 72 44 66 46 60 Z" fill="' + YELLOW + '"/></svg>')
BOOKMARK_SVG = ('<svg width="44" height="54" viewBox="0 0 44 54"><path id="{id}" d="M6 4 H38 V50 L22 38 L6 50 Z" '
                'fill="#fff" stroke="#0B0B0B" stroke-width="5" stroke-linejoin="round"/></svg>')
CART_SVG = ('<svg width="96" height="86" viewBox="0 0 96 86"><path d="M4 8 H18 L28 58 H80 L90 22 H22" fill="none" '
            'stroke="#0B0B0B" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
            '<circle cx="34" cy="76" r="7" fill="#0B0B0B"/><circle cx="74" cy="76" r="7" fill="#0B0B0B"/></svg>')
SPARK_SVG = ('<svg width="{s}" height="{s}" viewBox="0 0 100 100"><path d="M50 0 C54 36 64 46 100 50 C64 54 54 64 50 100 '
             'C46 64 36 54 0 50 C36 46 46 36 50 0 Z" fill="' + YELLOW + '" stroke="#0B0B0B" stroke-width="4"/></svg>')
ARROW_SVG = ('<svg width="110" height="70" viewBox="0 0 110 70"><path d="M10 10 L55 55 L100 10" fill="none" stroke="' + YELLOW +
             '" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/></svg>')


LBS_CSS = f"""
.row:not(.up) .hd, .col:not(.up) .hd {{ transform-origin: 0% 50%; }}
.col.up > .hd {{ transform-origin: 50% 0%; }}
.lbs {{ font-family: 'Montserrat', sans-serif; font-weight: 800; font-size: 40px; color: #fff; text-transform: uppercase;
       letter-spacing: 1px; white-space: nowrap; -webkit-text-stroke: 8px {INK}; paint-order: stroke fill; opacity: 0; }}
.anat {{ background: #fff; border: 6px solid {INK}; border-radius: 24px; padding: 10px 10px 8px; box-shadow: 0 10px 0 rgba(0,0,0,.4);
        display: flex; flex-direction: column; align-items: center; opacity: 0; }}
.anat .t {{ font-family: 'Montserrat', sans-serif; font-weight: 800; font-size: 28px; color: {INK}; text-transform: uppercase; margin-top: 6px; }}
.anat .c {{ font-family: 'Montserrat', sans-serif; font-weight: 600; font-size: 15px; color: #666; }}
.diag {{ background: #fff; border: 6px solid {INK}; border-radius: 26px; padding: 10px; box-shadow: 0 10px 0 rgba(0,0,0,.4); opacity: 0; }}
"""

# Side-view lunge: both knees at 90 degrees, front knee not past the toes (dashed red line).
LUNGE_SVG = f"""<svg width="300" height="300" viewBox="0 0 300 300">
  <line x1="10" y1="282" x2="290" y2="282" stroke="#bbb" stroke-width="4"/>
  <line id="{{p}}-toe" x1="250" y1="110" x2="250" y2="282" stroke="{RED}" stroke-width="5" stroke-dasharray="12 9" opacity="0"/>
  <g stroke="{INK}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" fill="none">
    <path d="M130 70 L130 160"/>
    <path d="M130 160 L210 160 L210 270 L250 274"/>
    <path d="M130 160 L120 262 L40 266"/>
    <path d="M130 86 L112 140"/>
  </g>
  <circle cx="130" cy="44" r="22" fill="{INK}"/>
  <circle cx="108" cy="158" r="20" fill="{PINK}" stroke="{INK}" stroke-width="5"/>
  <g id="{{p}}-m1" opacity="0"><path d="M210 186 L186 186 L186 160" fill="none" stroke="{PINK}" stroke-width="6"/>
    <text x="150" y="214" font-family="Anton" font-size="30" fill="{PINK}">90°</text></g>
  <g id="{{p}}-m2" opacity="0"><path d="M120 236 L96 236 L96 262" fill="none" stroke="{PINK}" stroke-width="6"/>
    <text x="52" y="226" font-family="Anton" font-size="30" fill="{PINK}">90°</text></g>
</svg>"""

# Top view of a sumo stance: feet wide, toes turned out ~45 degrees.
FOOT = '<g transform="translate({x} 170) rotate({r})"><ellipse cx="0" cy="0" rx="30" ry="62" fill="{fill}" stroke="#0B0B0B" stroke-width="6"/>' \
       '<circle cx="-14" cy="-70" r="9" fill="{fill}" stroke="#0B0B0B" stroke-width="4"/><circle cx="4" cy="-76" r="8" fill="{fill}" stroke="#0B0B0B" stroke-width="4"/>' \
       '<circle cx="19" cy="-70" r="7" fill="{fill}" stroke="#0B0B0B" stroke-width="4"/></g>'
FEET_SVG = f"""<svg width="300" height="300" viewBox="0 0 300 300">
  <line x1="70" y1="235" x2="70" y2="40" stroke="#bbb" stroke-width="4" stroke-dasharray="10 8"/>
  <line x1="230" y1="235" x2="230" y2="40" stroke="#bbb" stroke-width="4" stroke-dasharray="10 8"/>
  {FOOT.format(x=70, r=-45, fill='#ffffff')}
  {FOOT.format(x=230, r=45, fill='#ffffff')}
  <g id="{{p}}-arc" opacity="0" fill="none" stroke="{PINK}" stroke-width="6">
    <path d="M70 90 A80 80 0 0 0 13 113"/><path d="M230 90 A80 80 0 0 1 287 113"/></g>
  <g id="{{p}}-lab" opacity="0" font-family="Anton" font-size="34" fill="{PINK}">
    <text x="4" y="78">45°</text><text x="236" y="78">45°</text></g>
  <text x="150" y="292" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="28" fill="#0B0B0B">KAKI LEBAR</text>
</svg>"""


# Top view of a seated Russian twist: shoulders rotate around the spine, arms stay with the chest.
TWIST_SVG = f"""<svg width="300" height="300" viewBox="0 0 300 300">
  <ellipse cx="150" cy="165" rx="112" ry="40" fill="#f1f1f1" stroke="#bbb" stroke-width="4" stroke-dasharray="10 8"/>
  <g id="{{p}}-body">
    <rect x="60" y="148" width="180" height="34" rx="17" fill="#ffffff" stroke="{INK}" stroke-width="7"/>
    <circle cx="150" cy="165" r="30" fill="{INK}"/>
    <circle cx="150" cy="105" r="20" fill="{PINK}" stroke="{INK}" stroke-width="5"/>
  </g>
  <g id="{{p}}-arr" opacity="0" fill="none" stroke="{PINK}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round">
    <path d="M60 232 Q150 286 240 232"/><path d="M226 216 L242 232 L222 246"/><path d="M74 216 L58 232 L78 246"/>
  </g>
  <text x="150" y="40" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="28" fill="{INK}">PUTAR BAHU</text>
</svg>"""

# Front view, kneeling halo: kettlebell path circles the head, trunk braced (pink band).
HALO_SVG = f"""<svg width="300" height="300" viewBox="0 0 300 300">
  <line x1="40" y1="286" x2="260" y2="286" stroke="#bbb" stroke-width="4"/>
  <ellipse id="{{p}}-path" cx="150" cy="70" rx="70" ry="42" fill="none" stroke="{PINK}" stroke-width="6" stroke-dasharray="14 10" opacity="0"/>
  <g stroke="{INK}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" fill="none">
    <path d="M150 96 L150 200"/>
    <path d="M150 200 L118 222 L118 282"/><path d="M150 200 L182 222 L182 282"/>
    <path d="M150 116 L110 84 L132 50"/><path d="M150 116 L190 84 L168 50"/>
  </g>
  <circle cx="150" cy="76" r="22" fill="{INK}"/>
  <circle id="{{p}}-kb" cx="150" cy="30" r="18" fill="{PINK}" stroke="{INK}" stroke-width="5"/>
  <rect id="{{p}}-core" x="122" y="150" width="56" height="34" rx="10" fill="{GREEN}" stroke="{INK}" stroke-width="5" opacity="0"/>
</svg>"""

# Side view, seated leg raise: bent knees first (green), straight legs later (dashed grey).
LEGS_SVG = f"""<svg width="300" height="300" viewBox="0 0 300 300">
  <line x1="10" y1="268" x2="290" y2="268" stroke="#bbb" stroke-width="4"/>
  <path id="{{p}}-straight" d="M120 230 L280 150" stroke="#aaa" stroke-width="14" stroke-linecap="round" stroke-dasharray="16 12" fill="none" opacity="0"/>
  <g stroke="{INK}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" fill="none">
    <path d="M120 230 L80 110"/><path d="M84 130 L40 230 L30 262"/>
  </g>
  <path id="{{p}}-bent" d="M120 230 L190 150 L250 196" stroke="{GREEN}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" fill="none" opacity="0"/>
  <circle cx="74" cy="86" r="22" fill="{INK}"/>
  <circle cx="200" cy="248" r="18" fill="{PINK}" stroke="{INK}" stroke-width="5"/>
  <g id="{{p}}-ok" opacity="0"><circle cx="190" cy="118" r="22" fill="{GREEN}" stroke="{INK}" stroke-width="5"/>
    <path d="M178 118 l8 8 l14 -16" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></g>
</svg>"""


def header(sid, num, l1, l2, top=820):
    return f"""    <div class="row" style="top: {top}px; gap: 26px;">
      <div id="{sid}-badge" class="badge">#{num}</div>
      <div style="display:flex; flex-direction:column;">
        <div id="{sid}-t1" class="hd head">{l1}</div>
        <div id="{sid}-t2" class="hd head g">{l2}</div>
      </div>
    </div>"""


def anat(sid, left, img, title, w=160, top=300):
    return f"""    <div style="position:absolute; left: {left}px; top: {top}px;">
      <div id="{sid}-an" class="anat">
        <img src="assets/images/{img}" alt="{title}" style="display:block; width: {w}px;">
        <div class="t">Sasar:</div><div class="t" style="margin-top:0; color:{PINK};">{title}</div>
        <div class="c" data-layout-ignore>Gray's Anatomy (domain awam)</div>
      </div>
    </div>"""


def tip_col(sid, rows):
    return f"""    <div class="col" style="top: 770px; gap: 6px;">
      <div id="{sid}-pill" class="pill">Core tip</div>
{rows}
    </div>"""


# 23 Nov 2026 format: headline 100 px, sub-headline / save sticker 47 px, caption 40 px, chip/label 19 px,
# everything else at 2/3 of the previous scale (pills 24 px, card text 24 px).
H_CSS = """
.cbox { position: relative; display: inline-block; width: 300px; height: 1.08em; vertical-align: top; }
.cnum { position: absolute; left: 0; top: 0; white-space: nowrap; transform-origin: 0% 60%; }
.h150 { font-size: 100px; line-height: 1.0; }
.s70 { font-size: 47px; line-height: 1.08; -webkit-text-stroke-width: 6px; }
.anat .t { font-size: 19px !important; }
.anat .c { font-size: 11px !important; }
"""
K_CSS = f"""
.chip {{ font-family: 'Montserrat', sans-serif; font-weight: 800; font-size: 19px; letter-spacing: 1px; text-transform: uppercase;
        color: {INK}; background: {YELLOW}; border: 3px solid {INK}; border-radius: 999px; padding: 5px 14px; white-space: nowrap; }}
.pill {{ font-size: 24px; padding: 9px 22px; border-width: 4px; box-shadow: 0 6px 0 {INK}; gap: 10px; }}
.card {{ padding: 16px 20px; border-radius: 22px; border-width: 4px; }}
.lbl {{ font-size: 24px; }}
"""


REPOST_SVG = ('<svg width="30" height="30" viewBox="0 0 44 44"><g id="g01-rp" fill="none" stroke="#0B0B0B" stroke-width="5" '
              'stroke-linecap="round" stroke-linejoin="round"><path d="M8 18 a14 14 0 0 1 26 -6"/><path d="M36 26 a14 14 0 0 1 -26 6"/>'
              '<path d="M34 4 v8 h-8"/><path d="M10 40 v-8 h8"/></g></svg>')


def top_block(sid, sub, l1, l2, c2="g", sub_first=True, center=False, sub_color="y", top=318, extra=""):
    """Headline block in the top band (x 120-888, from y 318): sub-headline 47 px + two 100 px headline lines."""
    cls = "col up" if center else "col"
    sub_html = f'<div id="{sid}-s" class="hd s70 {sub_color}">{sub}</div>' if sub else ""
    lines = f'<div id="{sid}-t1" class="hd h150">{l1}</div>\n      <div id="{sid}-t2" class="hd h150 {c2}">{l2}</div>'
    inner = (sub_html + "\n      " + lines) if sub_first else (lines + "\n      " + sub_html)
    return f"""    <div class="{cls}" style="top: {top}px; width: 768px; gap: 0;"{extra}>
      {inner}
    </div>"""


def muscles(sid, imgs, title, left=632, top=600):
    """'Otot bekerja' card: one or two Gray's Anatomy plates, shown for the whole exercise clip."""
    pics = "".join(f'<img src="assets/images/{f}" alt="" style="display:block; width: {w}px;">' for f, w in imgs)
    return f"""    <div style="position:absolute; left: {left}px; top: {top}px;">
      <div id="{sid}-an" class="anat" style="padding: 8px 8px 6px; border-width: 4px; border-radius: 18px;">
        <div style="display:flex; gap: 4px;">{pics}</div>
        <div class="t">Otot bekerja:</div><div class="t" style="margin-top:0; color:{PINK};">{title}</div>
        <div class="c" data-layout-ignore>Gray's Anatomy (domain awam)</div>
      </div>
    </div>"""


TIMER_SVG = f"""<svg width="134" height="134" viewBox="0 0 230 230">
  <circle cx="115" cy="115" r="92" fill="#ffffff" stroke="{INK}" stroke-width="8"/>
  <circle cx="115" cy="115" r="76" fill="none" stroke="#e6e6e6" stroke-width="20"/>
  <circle id="{{p}}-ring" cx="115" cy="115" r="76" fill="none" stroke="{GREEN}" stroke-width="20" stroke-linecap="round"
          stroke-dasharray="477.5" stroke-dashoffset="477.5" transform="rotate(-90 115 115)"/>
  <text id="{{p}}-num" x="115" y="134" text-anchor="middle" font-family="Anton" font-size="62" fill="{INK}">1:00</text>
</svg>"""


# Rep moments (film seconds): goblet = bottom of the squat (head-top track), swing = kettlebell at its highest
# (mint-bell colour track), halo = kettlebell over the head. A rep while the reps block is still arriving is not counted.
REPS = {1: [25.15, 26.90, 28.65, 30.30, 32.05],
        2: [37.50, 39.05, 40.60, 42.15, 43.75],
        3: [48.50, 50.80, 53.00, 55.30]}
REPS_START = 12
HEADER_END = 2.80   # exercise name for the first 2.8 s of each 12 s exercise clip, then muscles + reps block
MUSCLE_END = 7.60   # muscle diagram from 2.9 s to 7.6 s, then the footage is left clear
REPS_LINE_PX = 47

# ---------------------------------------------------------------- Format B (V-Stepper PDF) pieces, Soft Kettlebell colours
B_CSS = f"""
.blk {{ display: inline-flex; align-items: center; gap: 14px; font-family: 'Anton', sans-serif; font-size: 47px; line-height: 1.12;
       text-transform: uppercase; letter-spacing: 1px; padding: 4px 22px 6px; border: 5px solid {INK}; border-radius: 16px;
       box-shadow: 0 8px 0 {INK}; white-space: nowrap; opacity: 0; }}
.blk.pink {{ background: {PINK}; color: #fff; }}
.blk.green {{ background: {GREEN}; color: {INK}; }}
.blk.yellow {{ background: {YELLOW}; color: {INK}; }}
.blk.white {{ background: #fff; color: {INK}; }}
.nb {{ width: 78px; height: 78px; border-radius: 50%; background: {PINK}; border: 6px solid {INK}; box-shadow: 0 8px 0 {INK};
      display: flex; align-items: center; justify-content: center; font-family: 'Anton', sans-serif; font-size: 58px;
      color: #fff; flex: none; opacity: 0; }}
.panel {{ position: absolute; left: 99px; width: 882px; background: rgba(11,11,11,.88); border: 5px solid #fff; border-radius: 30px;
         box-shadow: 0 14px 0 rgba(0,0,0,.45); opacity: 0; }}
.mp {{ font-family: 'Montserrat', sans-serif; font-weight: 900; font-size: 32px; text-transform: uppercase; letter-spacing: .5px;
      color: {INK}; background: {PINK}; border: 4px solid {INK}; border-radius: 999px; padding: 6px 24px 7px;
      box-shadow: 0 6px 0 {INK}; white-space: nowrap; opacity: 0; }}
.vl {{ font-family: 'Montserrat', sans-serif; font-weight: 900; font-size: 25px; color: #fff; text-align: center;
      letter-spacing: 2px; margin-top: 6px; }}
.chip2 {{ font-family: 'Montserrat', sans-serif; font-weight: 800; font-size: 19px; letter-spacing: 2px; text-transform: uppercase;
         color: {INK}; background: {YELLOW}; border-radius: 999px; padding: 4px 14px; white-space: nowrap; display: inline-block; }}
.note {{ font-family: 'Montserrat', sans-serif; font-weight: 700; font-size: 20px; line-height: 1.3; color: #cfcfcf; }}
.row28 {{ font-family: 'Montserrat', sans-serif; font-weight: 800; font-size: 28px; line-height: 1.22; color: #fff;
         display: flex; align-items: flex-start; gap: 10px; opacity: 0; }}
.row28 svg {{ flex: none; margin-top: 1px; }}
.pill32 {{ font-family: 'Montserrat', sans-serif; font-weight: 900; font-size: 32px; text-transform: uppercase; color: {INK};
          border: 4px solid {INK}; border-radius: 999px; padding: 8px 26px 9px; box-shadow: 0 6px 0 {INK}; white-space: nowrap;
          display: flex; align-items: center; gap: 12px; opacity: 0; }}
.pill32.green {{ background: {GREEN}; }} .pill32.white {{ background: #fff; }}
"""

WARN_SVG = (f'<svg width="44" height="40" viewBox="0 0 100 90"><path d="M50 6 L95 84 H5 Z" fill="{YELLOW}" stroke="{INK}" '
            f'stroke-width="8" stroke-linejoin="round"/><path d="M50 32 V56" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
            f'<circle cx="50" cy="70" r="6" fill="{INK}"/></svg>')
CK = CHECK_SVG.replace('width="54" height="54"', 'width="34" height="34"')
XX = (f'<svg width="34" height="34" viewBox="0 0 54 54"><circle cx="27" cy="27" r="25" fill="{RED}" stroke="{INK}" stroke-width="4"/>'
      f'<path d="M18 18 L36 36 M36 18 L18 36" stroke="#fff" stroke-width="6" stroke-linecap="round"/></svg>')


def edu_title(sid, num, title, top=300):
    """Format B education header: round pink number badge + 47 px title on a green block."""
    return f"""    <div class="row" style="top: {top}px; left: 99px; width: 882px; gap: 18px;" data-layout-allow-safe-zone>
      <div id="{sid}-nb" class="nb">{num}</div>
      <div id="{sid}-tt" class="blk green">{title}</div>
    </div>"""


def hl_block(sid, sub, l1, l2, top=300, sub_cls="pink", c2="g", left=120, width=840):
    """Format B headline: 47 px sub-headline on a coloured block + two 100 px headline lines."""
    return f"""    <div class="col" style="top: {top}px; left: {left}px; width: {width}px; gap: 4px;">
      <div id="{sid}-s" class="blk {sub_cls}">{sub}</div>
      <div id="{sid}-t1" class="hd h150" style="margin-top: 8px;">{l1}</div>
      <div id="{sid}-t2" class="hd h150 {c2}">{l2}</div>
    </div>"""


# ---- drawn front / back body (viewBox 100 x 200) with pink muscle groups
def _limb(pts, w):
    d = "M" + " L".join(f"{x} {y}" for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 5}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="#d8d8d8" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


BODY_BASE = (_limb([(25, 36), (17, 78), (13, 116)], 10) + _limb([(75, 36), (83, 78), (87, 116)], 10)
             + _limb([(41, 104), (39, 150), (38, 192)], 15) + _limb([(59, 104), (61, 150), (62, 192)], 15)
             + f'<path d="M25 32 Q50 26 75 32 L70 64 L66 96 Q50 110 34 96 L30 64 Z" fill="#d8d8d8" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
             + f'<rect x="45" y="22" width="10" height="10" fill="#d8d8d8" stroke="{INK}" stroke-width="2.5"/>'
             + f'<circle cx="50" cy="14" r="11" fill="#d8d8d8" stroke="{INK}" stroke-width="2.5"/>')
MUSCLE = {
    "front": {
        "shoulders": '<circle cx="26" cy="37" r="7"/><circle cx="74" cy="37" r="7"/>',
        "chest": '<ellipse cx="41" cy="44" rx="9" ry="6.5"/><ellipse cx="59" cy="44" rx="9" ry="6.5"/>',
        "core": '<rect x="42" y="55" width="16" height="38" rx="5"/>',
        "obliques": '<ellipse cx="35" cy="74" rx="4" ry="13"/><ellipse cx="65" cy="74" rx="4" ry="13"/>',
        "arms": '<ellipse cx="20" cy="58" rx="4.5" ry="11" transform="rotate(12 20 58)"/><ellipse cx="80" cy="58" rx="4.5" ry="11" transform="rotate(-12 80 58)"/>',
        "quads": '<ellipse cx="40" cy="127" rx="7.5" ry="19"/><ellipse cx="60" cy="127" rx="7.5" ry="19"/>',
    },
    "back": {
        "traps": '<path d="M38 32 Q50 28 62 32 L50 52 Z"/>',
        "shoulders": '<circle cx="26" cy="37" r="7"/><circle cx="74" cy="37" r="7"/>',
        "lats": '<ellipse cx="38" cy="62" rx="7" ry="14"/><ellipse cx="62" cy="62" rx="7" ry="14"/>',
        "lowback": '<rect x="43" y="74" width="14" height="20" rx="5"/>',
        "triceps": '<ellipse cx="20" cy="58" rx="4.5" ry="11" transform="rotate(12 20 58)"/><ellipse cx="80" cy="58" rx="4.5" ry="11" transform="rotate(-12 80 58)"/>',
        "glutes": '<ellipse cx="41" cy="108" rx="10" ry="9"/><ellipse cx="59" cy="108" rx="10" ry="9"/>',
        "hams": '<ellipse cx="40" cy="135" rx="7" ry="17"/><ellipse cx="60" cy="135" rx="7" ry="17"/>',
    },
}


def body_svg(sid, view, groups):
    hot = "".join(MUSCLE[view][g] for g in groups)
    return (f'<svg width="150" height="300" viewBox="0 0 100 200">{BODY_BASE}'
            f'<g id="{sid}-hot{view[0]}" fill="{PINK}" stroke="{INK}" stroke-width="2">{hot}</g></svg>')


def muscle_panel(sid, front, back, pills, top=290):
    ps = "\n".join(f'          <div id="{sid}-mp{i}" class="mp">{p}</div>' for i, p in enumerate(pills))
    return f"""    <div id="{sid}-mus" class="panel" style="top: {top}px; padding: 18px 24px 16px;" data-layout-allow-safe-zone>
      <div style="display:flex; align-items:center; gap: 26px;">
        <div><div style="display:flex; gap: 14px;">
          <div>{body_svg(sid, "front", front)}<div class="vl">DEPAN</div></div>
          <div>{body_svg(sid, "back", back)}<div class="vl">BELAKANG</div></div>
        </div></div>
        <div style="display:flex; flex-direction:column; align-items:flex-start; gap: 18px;">
          <span class="chip2">Otot bekerja</span>
{ps}
        </div>
      </div>
    </div>"""


def exercise_scene(sid, t0, t_end, n, l1, l2, front, back, pills):
    counts = [REPS_START - i for i in range(len(REPS[n]) + 1)]
    lines = "".join(f'<span id="{sid}-n{c}" class="cnum" style="opacity:{1 if i == 0 else 0}">{c} REPS <span class="g">&#215; 3 SET</span></span>'
                    for i, c in enumerate(counts))
    m = (hl_block(sid, f"SENAMAN #{n}", l1, l2) + "\n" + muscle_panel(sid, front, back, pills) + f"""
    <div class="col" style="top: 1262px; width: 330px; gap: 2px;" data-layout-allow-safe-zone>
      <div id="{sid}r-s" class="hd s70 y">SETIAP LATIHAN</div>
      <div id="{sid}r-t1" class="hd s70" style="font-size: {REPS_LINE_PX}px;"><span class="cbox">{lines}</span></div>
    </div>
    <div style="position:absolute; left: 500px; top: 1214px;" data-layout-allow-safe-zone>
      <div id="{sid}-tm" class="card" style="background:{YELLOW}; border-color:{INK}; padding: 10px 14px 8px; display:flex; flex-direction:column; align-items:center;">
        {TIMER_SVG.replace('{p}', sid)}
        <div class="lbl" style="color:{INK}; font-size: 24px; margin-top: 4px;">Rehat</div>
        <div class="lbl" style="color:{INK}; font-size: 19px; font-weight: 700;">setiap set</div>
      </div>
    </div>""")
    h = t0 + HEADER_END
    t_tm, d_tm = h + 1.0, t_end - h - 1.3   # rest timer runs 1:00 -> 0:00 over the rest of the exercise clip
    me = t0 + MUSCLE_END
    s = (popin("s", t0 + 0.20, 0.6) + slam("t1", t0 + 0.40) + slam("t2", t0 + 0.65, 1.4)
         + out(["s", "t1", "t2"], h)
         + popin("mus", h + 0.10, 0.85, 0.36)
         + "".join(slide(f"mp{i}", h + 0.45 + 0.22 * i, 60) for i in range(len(pills)))
         + f'      tl.fromTo([q("hotf"), q("hotb")], {{ opacity: 1 }}, {{ opacity: 0.45, duration: 0.45, yoyo: true, repeat: 7, ease: "sine.inOut" }}, T({h + 0.5:.2f}));\n'
         + out(["mus"], me)
         + f'      tl.fromTo("#{sid}r-s", {{ opacity: 0, filter: "blur(14px)", y: 24 }}, {{ opacity: 1, filter: "blur(0px)", y: 0, duration: 0.2, ease: "power4.out" }}, T({h + 0.20:.2f}));\n'
         + f'      tl.fromTo("#{sid}r-t1", {{ opacity: 0, scale: 1.4 }}, {{ opacity: 1, scale: 1, duration: 0.32, ease: "expo.out" }}, T({h + 0.30:.2f}));\n'
         + popin("tm", h + 0.70, 0.5)
         + f'      tl.fromTo(q("ring"), {{ attr: {{ "stroke-dashoffset": 477.5 }} }}, {{ attr: {{ "stroke-dashoffset": 0 }}, duration: {d_tm:.2f}, ease: "none" }}, T({t_tm:.2f}));\n'
         + f'''      (function () {{
        const el = document.querySelector("#{sid}-num"), o = {{ v: 60 }};
        const show = () => {{ const n = Math.ceil(o.v - 1e-6); el.textContent = n >= 60 ? "1:00" : "0:" + String(n).padStart(2, "0"); }};
        tl.fromTo(o, {{ v: 60 }}, {{ v: 0, duration: {d_tm:.2f}, ease: "none", onUpdate: show, onStart: show, onComplete: show }}, T({t_tm:.2f}));
      }})();
'''
         + f'      tl.to(["#{sid}r-s", "#{sid}r-t1", q("tm")], {{ opacity: 0, filter: "blur(10px)", scale: 0.92, duration: 0.16, ease: "power2.in" }}, T({t_end - 0.18:.2f}));\n'
         + f'      tl.set(["#{sid}r-s", "#{sid}r-t1", q("tm")], {{ opacity: 0 }}, T({t_end - 0.01:.2f}));\n')
    for i, t in enumerate(REPS[n]):
        a, b = counts[i], counts[i + 1]
        s += (f'      tl.set(q("n{a}"), {{ opacity: 0 }}, T({t:.2f}));\n'
              f'      tl.set(q("n{b}"), {{ opacity: 1 }}, T({t:.2f}));\n'
              f'      tl.fromTo(q("n{b}"), {{ scale: 1.45, color: "{YELLOW}" }}, {{ scale: 1, color: "#ffffff", duration: 0.35, ease: "back.out(2)", immediateRender: false }}, T({t:.2f}));\n')
    return m, s




# ======================================================================================================
# trim-peha-goblet: the supplied edit stays exactly as it is (picture, cuts, voiceover, sound). This
# project only lays a hook headline, infographics and pills over it, timed to the voiceover words.
# ======================================================================================================
SRC_DUR = 48.39

P_CSS = f"""
.pl {{ font-family: 'Montserrat', sans-serif; font-weight: 900; font-size: 32px; text-transform: uppercase; color: {INK};
      background: #fff; border: 4px solid {INK}; border-radius: 999px; padding: 8px 26px 9px; box-shadow: 0 6px 0 {INK};
      white-space: nowrap; display: inline-flex; align-items: center; gap: 12px; opacity: 0; }}
.pl.green {{ background: {GREEN}; }} .pl.pink {{ background: {PINK}; color: #fff; }} .pl.yellow {{ background: {YELLOW}; }}
.pl.dark {{ background: rgba(11,11,11,.88); color: #fff; border-color: #fff; box-shadow: 0 6px 0 rgba(0,0,0,.5); }}
.stack {{ position: absolute; left: 99px; width: 882px; display: flex; flex-direction: column; align-items: flex-start; gap: 16px; }}
.tile {{ width: 150px; border-radius: 22px; background: {PINK}; border: 5px solid {INK}; box-shadow: 0 8px 0 {INK};
        display: flex; flex-direction: column; align-items: center; padding: 8px 0 10px; opacity: 0; }}
.tile .a {{ font-family: 'Montserrat', sans-serif; font-weight: 900; font-size: 22px; color: #fff; letter-spacing: 1px; }}
.tile .b {{ font-family: 'Anton', sans-serif; font-size: 80px; line-height: 1; color: #fff; -webkit-text-stroke: 6px {INK}; paint-order: stroke fill; }}
.tile .c {{ font-family: 'Montserrat', sans-serif; font-weight: 900; font-size: 22px; color: {INK}; text-transform: uppercase; }}
.rest {{ display: flex; flex-direction: column; align-items: center; gap: 2px; opacity: 0; }}
.rest .t {{ font-family: 'Montserrat', sans-serif; font-weight: 900; font-size: 20px; color: #fff; text-transform: uppercase; }}
.dp {{ display: flex; flex-direction: column; align-items: center; gap: 4px; opacity: 0; }}
.dp .n {{ font-family: 'Anton', sans-serif; font-size: 38px; color: #fff; letter-spacing: 1px; }}
"""

STOPWATCH = (f'<svg width="54" height="58" viewBox="0 0 100 108"><rect x="40" y="2" width="20" height="12" rx="4" fill="{YELLOW}" stroke="{INK}" stroke-width="5"/>'
             f'<circle cx="50" cy="62" r="40" fill="#fff" stroke="{INK}" stroke-width="7"/>'
             f'<path d="M50 62 V36" stroke="{INK}" stroke-width="8" stroke-linecap="round"/><path d="M50 62 L68 72" stroke="{PINK}" stroke-width="8" stroke-linecap="round"/></svg>')
KB_SVG = (f'<svg width="120" height="140" viewBox="0 0 118 140"><path d="M34 62 C26 18 92 18 84 62" fill="none" stroke="#B9A4FF" stroke-width="13" stroke-linecap="round"/>'
          f'<path d="M34 62 C26 18 92 18 84 62" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round" opacity=".55"/>'
          f'<circle cx="59" cy="92" r="44" fill="#8E5BFF" stroke="{INK}" stroke-width="6"/>'
          f'<text x="59" y="104" text-anchor="middle" font-family="Anton" font-size="34" fill="#fff">4KG</text></svg>')


def depth_fig(kind):
    """Side-view squat figure holding a kettlebell at the chest: deep / parallel / partial."""
    J = {"deep": dict(knee=(74, 118), hip=(40, 132), sh=(56, 84), hd=(62, 68)),
         "parallel": dict(knee=(72, 112), hip=(38, 112), sh=(50, 66), hd=(55, 50)),
         "partial": dict(knee=(64, 108), hip=(40, 90), sh=(48, 44), hd=(51, 28))}[kind]
    ank = (54, 150)
    k, h, s, d = J["knee"], J["hip"], J["sh"], J["hd"]
    lim = lambda a, b, w=9: (f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{INK}" stroke-width="{w + 5}" stroke-linecap="round"/>'
                             f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="#fff" stroke-width="{w}" stroke-linecap="round"/>')
    bell = (s[0] + 14, s[1] + 14)
    return (f'<svg width="200" height="190" viewBox="0 0 120 160">'
            f'<line x1="6" y1="{k[1]}" x2="114" y2="{k[1]}" stroke="{YELLOW}" stroke-width="2.5" stroke-dasharray="6 5"/>'
            f'<line x1="6" y1="154" x2="114" y2="154" stroke="#fff" stroke-width="3"/>'
            + lim(ank, k) + lim(k, h, 11) + lim(h, s, 12)
            + f'<circle cx="{d[0]}" cy="{d[1]}" r="10" fill="#fff" stroke="{INK}" stroke-width="4"/>'
            + f'<circle cx="{bell[0]}" cy="{bell[1]}" r="9" fill="{GREEN}" stroke="{INK}" stroke-width="3.5"/>'
            + f'<path d="M{ank[0] - 2} 152 h16" stroke="{INK}" stroke-width="7" stroke-linecap="round"/></svg>')


def rot_svg(sid, ccw=False):
    """Circular arrow around a head: the halo path. Mirrored for the other direction."""
    flip = ' transform="translate(120 0) scale(-1 1)"' if ccw else ""
    return (f'<svg width="130" height="130" viewBox="0 0 120 120"><g{flip}>'
            f'<circle cx="60" cy="60" r="17" fill="#fff" stroke="{INK}" stroke-width="5"/>'
            f'<g id="{sid}"><path d="M60 16 A44 44 0 1 1 21.9 38" fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M60 16 A44 44 0 1 1 21.9 38" fill="none" stroke="{YELLOW}" stroke-width="8" stroke-linecap="round"/>'
            f'<path d="M28.5 25.5 L28.6 47 L10.8 37.2 Z" fill="{YELLOW}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
            f'<circle cx="60" cy="16" r="9" fill="{GREEN}" stroke="{INK}" stroke-width="3.5"/></g></g></svg>')


def scenes():
    files = {}
    css = H_CSS + K_CSS + B_CSS + P_CSS + f"""
.ttl {{ font-family: 'Montserrat', sans-serif; font-weight: 900; font-size: 32px; text-transform: uppercase; color: #fff; letter-spacing: .5px; }}
.panel {{ background: rgba(11,11,11,.5); }}   /* lighter black backing, as approved on the last edits */
.rt {{ display: flex; flex-direction: column; align-items: center; gap: 4px; opacity: 0; }}
.rt .n {{ font-family: 'Anton', sans-serif; font-size: 80px; line-height: 1; color: #fff; -webkit-text-stroke: 6px {INK}; paint-order: stroke fill; }}
.steps {{ display: inline-flex; flex-direction: column; align-items: flex-start; gap: 12px; margin-top: 14px; text-align: left; }}
.st {{ display: flex; align-items: center; gap: 14px; opacity: 0; font-family: 'Montserrat', sans-serif; font-weight: 900; font-size: 30px;
      color: #fff; text-transform: uppercase; white-space: nowrap; }}
.st .k {{ width: 48px; height: 48px; border-radius: 50%; background: {YELLOW}; border: 4px solid {INK}; flex: none; display: flex;
         align-items: center; justify-content: center; font-family: 'Anton', sans-serif; font-size: 32px; color: {INK}; }}
/* Every text block and infographic centred on the frame, each group in the middle of the video (client format) */
.stack {{ align-items: center; text-align: center; }}
.col {{ align-items: center; text-align: center; }}
.col:not(.up) .hd {{ transform-origin: 50% 50%; }}
.panel {{ text-align: center; }}
.vc {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; display: flex; flex-direction: column;
      align-items: center; justify-content: center; gap: 16px; pointer-events: none; }}
.vc > .stack, .vc > .col, .vc > .panel {{ position: relative; top: auto !important; left: auto !important; }}
"""

    def put(sid, st, en, m, s, extra=""):
        m = f'    <div class="vc" data-layout-allow-safe-zone>\n{m}\n    </div>'
        files[sid] = (st, en - st, scene_file(sid, st, en - st, m, s, css + extra))

    ck = CK.replace('width="34" height="34"', 'width="30" height="30"')
    xx = XX.replace('width="34" height="34"', 'width="30" height="30"')
    fl = FLAME_SVG.replace('width="92" height="118"', 'width="24" height="31"')
    pulse = lambda sel, t, n=1: ('      tl.fromTo(q("' + sel + '"), { scale: 1 }, { scale: 1.08, duration: 0.1, yoyo: true, repeat: ' + str(n)
                                 + ', ease: "power2.out", immediateRender: false }, T(' + str(t) + '));\n')

    # ---- g01 hook (0 - 4.98): "Wanita yang ada gelebeh kat tepi perut, nak trim masa bulan puasa nanti kan?
    #      Korang wajib buat senaman padu ni."
    m = f"""    <div class="stack" data-layout-allow-safe-zone>
      <div id="g01-w" class="pl pink">Wanita, ini untuk korang</div>
    </div>
    <div class="col" style="left: 99px; width: 882px; gap: 4px;" data-layout-allow-safe-zone>
      <div id="g01-t1" class="hd h150">ADA <span class="y">GELEBEH</span></div>
      <div id="g01-t2" class="hd h150">TEPI <span class="p">PERUT?</span></div>
      <div id="g01-s" class="blk green" style="margin-top: 12px;">TRIM MASA PUASA NI!</div>
      <div id="g01-p" class="pl yellow" style="margin-top: 14px;">{ck}Wajib buat senaman padu ni</div>
    </div>"""
    s = (popin("w", 0.05, 0.5)
         + '      tl.fromTo(q("t1"), { opacity: 0, scale: 1.35 }, { opacity: 1, scale: 1, duration: 0.3, ease: "expo.out" }, T(0.42));\n'
         + slam("t2", 0.88, 1.4) + stamp("s", 1.76, -2) + popin("p", 3.28, 0.5) + pulse("p", 3.96)
         + out(["w", "t1", "t2", "s", "p"], 4.86))
    put("g01", 0.0, 4.98, m, s)

    # ---- g02 exercise name (4.98 - 6.44): "Nama dia latihan halos."
    m = f"""    <div class="stack" data-layout-allow-safe-zone>
      <span id="g02-c" class="chip2" style="opacity:0;">Nama senaman</span>
      <div id="g02-tt" class="blk green" style="font-size: 72px; padding: 2px 26px 6px;">HALOS</div>
    </div>"""
    s = popin("c", 5.02, 0.5) + stamp("tt", 5.76, -2) + out(["c", "tt"], 6.34)
    put("g02", 4.98, 6.44, m, s)

    # ---- g03 muscles (6.44 - 10.3): shoulders, arms and abs all at once
    m = muscle_panel("g03", ["shoulders", "arms", "core", "obliques"], ["shoulders", "triceps", "traps"],
                     ["Bahu", "Lengan", "Perut", "Sekaligus!"], top=1000)
    m = m.replace('<svg width="150" height="300" viewBox="0 0 100 200">', '<svg width="118" height="236" viewBox="0 0 100 200">')
    m = m.replace(f'id="g03-mp3" class="mp"', f'id="g03-mp3" class="mp" style="background:{GREEN};"')
    m = m.replace('<div style="display:flex; align-items:center; gap: 26px;">', '<div style="display:flex; align-items:center; justify-content:center; gap: 26px;">')
    m = m.replace('<div style="display:flex; flex-direction:column; align-items:flex-start; gap: 18px;">', '<div style="display:flex; flex-direction:column; align-items:center; gap: 18px;">')
    s = (popin("mus", 6.50, 0.85, 0.36)
         + slide("mp0", 7.58, 60) + slide("mp1", 7.98, 60) + slide("mp2", 8.70, 60) + slide("mp3", 9.40, 60)
         + '      tl.fromTo([q("hotf"), q("hotb")], { opacity: 1 }, { opacity: 0.45, duration: 0.45, yoyo: true, repeat: 3, ease: "sine.inOut" }, T(7.58));\n'
         + out(["mus"], 10.20))
    put("g03", 6.44, 10.32, m, s)

    # ---- g04 (10.32 - 15.6): looks easy, but many muscles benefit; burns plenty of calories too
    m = f"""    <div class="stack" data-layout-allow-safe-zone>
      <div id="g04-p0" class="pl">Nampak mudah je kan?</div>
      <div id="g04-p1" class="pl green">{ck}Tapi banyak otot dapat manfaat</div>
      <div id="g04-p2" class="pl yellow">{fl}Kalori pun banyak terbakar!</div>
    </div>"""
    s = (popin("p0", 10.40, 0.5) + slide("p1", 11.52, -60) + slide("p2", 14.00, -60) + pulse("p2", 14.70)
         + out(["p0", "p1", "p2"], 15.50))
    put("g04", 10.32, 15.62, m, s)

    # ---- g05 how-to infographic (15.62 - 24.62): hold with two hands, turn it upside down, circle round the head,
    #      10 times each direction
    steps = [("1", "Pegang dengan 2 tangan", 17.48), ("2", "Terbalikkan kettlebell", 18.94), ("3", "Pusing keliling kepala", 21.16)]
    rows = "".join(f'<div id="g05-s{i}" class="st"><span class="k">{k}</span>{t}</div>' for i, (k, t, _) in enumerate(steps))
    m = f"""    <div id="g05-card" class="panel" style="padding: 16px 24px 18px;" data-layout-allow-safe-zone>
      <span class="chip2">Cara buat</span>
      <div><div class="steps">{rows}</div></div>
      <div style="display:flex; justify-content:space-around; align-items:flex-end; margin-top: 14px;">
        <div id="g05-a" class="rt">{rot_svg("g05-ra")}<div class="n">10&#215;</div><span class="chip2">Ikut arah jam</span></div>
        <div id="g05-b" class="rt">{rot_svg("g05-rb", ccw=True)}<div class="n">10&#215;</div><span class="chip2">Lawan arah jam</span></div>
      </div>
    </div>"""
    s = (popin("card", 15.70, 0.85, 0.36) + "".join(slide(f"s{i}", t, -50) for i, (_, _, t) in enumerate(steps))
         + popin("a", 22.72, 0.5) + popin("b", 23.36, 0.5)
         + '      tl.fromTo(q("ra"), { rotation: 0 }, { rotation: 360, duration: 1.2, ease: "none", repeat: 1, svgOrigin: "60 60" }, T(22.80));\n'
         + '      tl.fromTo(q("rb"), { rotation: 0 }, { rotation: 360, duration: 1.2, ease: "none", svgOrigin: "60 60" }, T(23.44));\n'
         + out(["card", "a", "b"] + [f"s{i}" for i in range(3)], 24.50))
    put("g05", 15.62, 24.62, m, s)

    # ---- g06 (24.62 - 29.84): don't worry, it won't make you sado; it helps trim stubborn fat
    m = f"""    <div class="stack" data-layout-allow-safe-zone>
      <div id="g06-p0" class="pl pink">Jangan risau!</div>
      <div id="g06-p1" class="pl">{xx}Tak buat korang jadi sado</div>
      <div id="g06-p2" class="pl green">{ck}Bantu trim lemak degil</div>
    </div>"""
    s = (popin("p0", 24.70, 0.5) + slide("p1", 26.06, -60) + slide("p2", 28.34, -60) + pulse("p2", 28.90)
         + out(["p0", "p1", "p2"], 29.74))
    put("g06", 24.62, 29.86, m, s)

    # ---- g07 (29.86 - 36.36): can't stand / knee problems? do it kneeling or sitting on a chair
    m = f"""    <div class="stack" data-layout-allow-safe-zone>
      <div id="g07-p0" class="pl pink">Tak larat berdiri?</div>
      <div id="g07-p1" class="pl pink">Ada masalah lutut?</div>
      <div id="g07-p2" class="pl">{ck}Boleh buat sambil melutut</div>
      <div id="g07-p3" class="pl">{ck}Atau duduk atas kerusi</div>
    </div>"""
    s = (popin("p0", 30.20, 0.5) + popin("p1", 31.80, 0.5) + slide("p2", 33.78, -60) + slide("p3", 34.76, -60)
         + out(["p0", "p1", "p2", "p3"], 36.30))
    put("g07", 29.86, 36.38, m, s)

    # ---- g08 (36.38 - 39.62): at home, use the soft kettlebell
    m = f"""    <div class="stack" data-layout-allow-safe-zone>
      <div id="g08-p0" class="pl">Nak buat kat rumah?</div>
      <div id="g08-p1" class="pl green">{ck}Pakai kettlebell jenis lembut</div>
    </div>"""
    s = popin("p0", 36.44, 0.5) + slide("p1", 37.96, -60) + out(["p0", "p1"], 39.52)
    put("g08", 36.38, 39.64, m, s)

    # ---- g09 (39.64 - 43.12): drop it and the floor doesn't crack, the foot doesn't hurt
    m = f"""    <div class="stack" data-layout-allow-safe-zone>
      <div id="g09-p0" class="pl yellow">Kalau terjatuh pun:</div>
      <div id="g09-p1" class="pl">{ck}Lantai tak pecah</div>
      <div id="g09-p2" class="pl">{ck}Kaki tak sakit</div>
    </div>"""
    s = popin("p0", 39.68, 0.5) + slide("p1", 40.18, -60) + slide("p2", 41.12, -60) + out(["p0", "p1", "p2"], 43.02)
    put("g09", 39.64, 43.14, m, s)

    # ---- g10 CTA (43.14 - end): yellow bag below, grab now, many weights low on stock
    m = f"""    <div class="stack" data-layout-allow-safe-zone>
      <div id="g10-p0" class="pl yellow">{CART_SVG.replace('width="96" height="86"', 'width="34" height="30"')}Grab kat beg kuning sekarang</div>
      <div id="g10-p1" class="pl pink">Banyak berat dah low stock!</div>
    </div>"""
    s = (popin("p0", 43.86, 0.5) + popin("p1", 46.10, 0.5) + pulse("p0", 45.48, 2) + pulse("p1", 46.80, 1))
    put("g10", 43.14, SRC_DUR, m, s)
    return files


def index_file(files):
    hosts = []
    for sid, (st, du, _) in files.items():
        hosts.append(f'''      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html"
           data-start="{st}" data-duration="{du:.4f}" data-track-index="1" data-track-kind="graphics"
           data-width="{W}" data-height="{H}" style="z-index: 20;"></div>''')
    return f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; background: #000; }}
      #src {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{SRC_DUR}" data-fps="{FPS}"
         data-width="{W}" data-height="{H}">
      <!-- The supplied edit, untouched: picture, cuts, voiceover and sound at full level -->
      <video id="src" class="clip" src="assets/footage/source.mp4" data-start="0" data-duration="{SRC_DUR}"
             data-media-start="0" data-track-index="0" playsinline data-has-audio="true" data-volume="1"></video>

      <!-- Hook headline, infographics and pills only -->
{chr(10).join(hosts)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


TEXT_SCALE = 0.8   # same reduced text scale as the last approved edit (headline 80 px)


def shrink_text(html):
    import re
    f = lambda m: f"{m.group(1)}{round(float(m.group(2)) * TEXT_SCALE, 1):g}{m.group(3)}"
    html = re.sub(r"(font-size:\s*)([\d.]+)(px)", f, html)
    html = re.sub(r'(font-size=")([\d.]+)(")', f, html)
    html = re.sub(r"(-webkit-text-stroke(?:-width)?:\s*)([\d.]+)(px)", f, html)
    return html


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
    files = scenes()
    for sid, (_, _, html) in files.items():
        open(os.path.join(ROOT, "compositions", sid + ".html"), "w").write(shrink_text(html))
    open(os.path.join(ROOT, "index.html"), "w").write(index_file(files))
    print(f"{len(files)} overlay scenes, {SRC_DUR}s")
