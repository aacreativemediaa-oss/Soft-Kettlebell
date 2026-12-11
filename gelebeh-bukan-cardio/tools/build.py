"""Generate the HyperFrames project for "Nak trim gelebeh jangan fokus cardio" (no voiceover, 12 reps x 3 set).

Format B (V-Stepper format PDF) with the Soft Kettlebell colours: 1080x1920 60 fps, no music, footage at -57 LUFS,
9 clips, one-shot intro at normal speed, every clip zooms 1.18 -> 1.04 in 0.35 s then pushes slowly, white flash
on every cut, vignette + pink->green progress bar, headline 100 px / sub 47 px on coloured blocks / chips 19 px,
numbered education badges, drawn infographics (VS card, afterburn graph, front/back muscle diagram, 2026->2027
calendar), no caption track (all text is motion graphics), synthesised SFX kept low.

    python3 tools/build.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
W, H, FPS = 1080, 1920, 60

CLIPS = json.load(open(os.path.join(HERE, "clips.json")))
CUTS = [c["start"] for c in CLIPS[1:]]
DUR = CLIPS[-1]["end"]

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


AFTERBURN_SVG = f"""<svg width="824" height="270" viewBox="0 0 824 270">
  <defs>
    <linearGradient id="g03-tail" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FF7A00"/><stop offset="1" stop-color="{YELLOW}" stop-opacity=".55"/></linearGradient>
    <clipPath id="g03-clip"><rect id="g03-wipe" x="0" y="0" width="0" height="270"/></clipPath>
  </defs>
  <line x1="60" y1="222" x2="806" y2="222" stroke="#fff" stroke-width="4"/>
  <line x1="60" y1="222" x2="60" y2="14" stroke="#fff" stroke-width="4"/>
  <path d="M806 222 l-14 -8 v16 Z M60 14 l-8 14 h16 Z" fill="#fff"/>
  <text x="40" y="120" transform="rotate(-90 40 120)" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="20" fill="#cfcfcf">KALORI DIBAKAR</text>
  <text x="800" y="252" text-anchor="end" font-family="Montserrat" font-weight="800" font-size="20" fill="#cfcfcf">MASA</text>
  <g clip-path="url(#g03-clip)">
    <path d="M140 218 C160 120 170 62 200 56 L380 52 L410 54 L410 218 Z" fill="{PINK}"/>
    <path d="M410 54 C470 120 520 168 600 190 C660 205 720 212 800 216 L800 218 L410 218 Z" fill="url(#g03-tail)"/>
    <path d="M62 216 L140 216 C160 120 170 62 200 56 L380 52 L410 54 C470 120 520 168 600 190 C660 205 720 212 800 216"
          fill="none" stroke="#fff" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>
    <text x="275" y="150" text-anchor="middle" font-family="Anton" font-size="40" fill="#fff" stroke="{INK}" stroke-width="5" paint-order="stroke fill">SENAMAN</text>
  </g>
  <text x="100" y="206" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="20" fill="#cfcfcf">REHAT</text>
</svg>"""


def scenes():
    c = {x["id"]: x for x in CLIPS}
    files = {}
    css = H_CSS + K_CSS + B_CSS

    def win(cid):
        return c[cid]["start"], c[cid]["end"] - c[cid]["start"]

    def put(sid, cid, m, s, extra=""):
        st, du = win(cid)
        files[sid] = (st, du, scene_file(sid, st, du, m, s, css + extra))

    # ---------------- g01 hook (one shot on the running track) + save & repost sticker (mini hook)
    m = f"""    <div class="col" style="top: 640px; left: 120px; width: 840px; gap: 4px;" data-layout-allow-safe-zone>
      <div id="g01-t1" class="hd h150">NAK TRIM</div>
      <div style="display:flex; align-items:center; gap: 16px;"><div id="g01-t2" class="hd h150 y">GELEBEH?</div><div id="g01-fl" style="opacity:0">{FLAME_SVG.replace('width="92" height="118"', 'width="70" height="90"')}</div></div>
      <div id="g01-s" class="blk pink" style="margin-top: 10px;">{WARN_SVG}JANGAN FOKUS CARDIO</div>
    </div>
    <div class="col" style="top: 1060px; left: 120px; width: 840px;" data-layout-allow-safe-zone>
      <div id="g01-save" class="blk green" style="flex-direction: column; align-items: flex-start; gap: 0; padding: 6px 24px 8px;">
        <div style="display:flex; align-items:center; gap: 14px;">{BOOKMARK_SVG.format(id='g01-mark').replace('width="44" height="54"', 'width="34" height="42"')}{REPOST_SVG.replace('width="30" height="30"', 'width="40" height="40"')}SAVE &amp; REPOST VIDEO</div>
        <div>SEBELUM HILANG!</div>
      </div>
    </div>"""
    s = (f'      tl.fromTo(q("t1"), {{ opacity: 0, scale: 1.35 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "expo.out" }}, 0.03);\n'
         + slam("t2", 0.35, 1.6) + popin("fl", 0.55, 0.3) + stamp("s", 1.00, -2)
         + '      tl.fromTo(q("fl"), { scale: 1 }, { scale: 1.12, duration: 0.3, yoyo: true, repeat: 7, ease: "sine.inOut" }, T(1.0));\n'
         + popin("save", 2.60, 0.5)
         + '      tl.fromTo(q("mark"), { fill: "#ffffff" }, { fill: "' + YELLOW + '", duration: 0.12 }, T(3.10));\n'
         + '      tl.fromTo(q("rp"), { rotation: 0 }, { rotation: 360, duration: 0.5, ease: "power2.inOut", svgOrigin: "22 22" }, T(3.30));\n'
         + '      tl.fromTo(q("save"), { scale: 1 }, { scale: 1.08, duration: 0.1, yoyo: true, repeat: 1, ease: "power2.out" }, T(3.10));\n'
         + out(["t1", "t2", "fl", "s", "save"], 5.30))
    put("g01", "c01", m, s)

    # ---------------- g02 education 1: cardio vs weights
    m = edu_title("g02", "1", "CARDIO VS LATIHAN BERAT") + f"""
    <div id="g02-vs" class="panel" style="top: 420px; padding: 22px 26px 18px;" data-layout-allow-safe-zone>
      <div style="display:flex; gap: 22px; align-items: stretch;">
        <div style="flex: 1;">
          <div class="hd s70" style="opacity:1; color:#fff;">CARDIO</div>
          <div style="display:flex; flex-direction:column; gap: 12px; margin-top: 10px;">
            <div id="g02-a1" class="row28">{CK}<span>Bakar kalori masa bersenam</span></div>
            <div id="g02-a2" class="row28">{XX}<span>Kurang bina otot</span></div>
          </div>
        </div>
        <div style="width: 4px; background: rgba(255,255,255,.35); border-radius: 2px;"></div>
        <div style="flex: 1.1;">
          <div class="hd s70 g" style="opacity:1;">LATIHAN BERAT</div>
          <div style="display:flex; flex-direction:column; gap: 12px; margin-top: 10px;">
            <div id="g02-b1" class="row28">{CK}<span>Bakar kalori + afterburn</span></div>
            <div id="g02-b2" class="row28">{CK}<span>Bina &amp; kekalkan otot</span></div>
            <div id="g02-b3" class="row28">{CK}<span>Metabolisma rehat naik</span></div>
          </div>
        </div>
      </div>
      <div id="g02-nt" class="note" style="margin-top: 16px; opacity: 0;" data-layout-ignore>Kajian: 10 minggu latihan berat &#8594; otot +1.4 kg, lemak &#8722;1.8 kg, metabolisma rehat +7% (Westcott 2012, Curr Sports Med Rep)</div>
    </div>
    <div class="row" style="top: 880px; left: 99px; width: 882px;" data-layout-allow-safe-zone>
      <div id="g02-ok" class="pill32 green">{CK}Cara betul: fokus latihan berat</div>
    </div>"""
    s = (popin("nb", 5.70, 0.3) + slide("tt", 5.85, -80) + popin("vs", 6.25, 0.85, 0.36)
         + slide("a1", 6.60, -60) + slide("a2", 7.05, -60)
         + slide("b1", 7.55, 60) + slide("b2", 7.95, 60) + slide("b3", 8.35, 60)
         + blurin("nt", 8.80) + stamp("ok", 9.70, -2)
         + out(["nb", "tt", "vs", "a1", "a2", "b1", "b2", "b3", "nt", "ok"], 13.30))
    put("g02", "c02", m, s)

    # ---------------- g03 education 2: afterburn effect (drawn graph, no big numbers on screen)
    m = edu_title("g03", "2", "AFTERBURN EFFECT") + f"""
    <div id="g03-gr" class="panel" style="top: 760px; padding: 16px 24px 14px;" data-layout-allow-safe-zone>
      <div style="position: relative;">{AFTERBURN_SVG}
        <div id="g03-ab" class="blk yellow" style="position:absolute; left: 470px; top: 70px; font-size: 32px; padding: 2px 14px 4px;">AFTERBURN {FLAME_SVG.replace('width="92" height="118"', 'width="26" height="34"')}</div>
      </div>
      <div id="g03-nt" class="note" style="opacity: 0; margin-top: 4px;" data-layout-ignore>*Latihan intensiti tinggi: &#177;6&#8211;15% kalori tambahan daripada kalori sesi senaman (ACE; Cleveland Clinic; B&#248;rsheim &amp; Bahr 2003)</div>
    </div>
    <div class="row" style="top: 420px; left: 99px; width: 882px;" data-layout-allow-safe-zone>
      <div id="g03-ok" class="pill32 white">{CK}Badan terus bakar kalori lepas senaman</div>
    </div>"""
    s = (popin("nb", 13.70, 0.3) + slide("tt", 13.85, -80) + popin("gr", 14.20, 0.85, 0.36)
         + '      tl.fromTo(q("wipe"), { attr: { width: 0 } }, { attr: { width: 824 }, duration: 1.8, ease: "power1.inOut" }, T(14.45));\n'
         + popin("ab", 15.80, 0.4) + slide("ok", 16.30, -60) + blurin("nt", 16.70)
         + out(["nb", "tt", "gr", "ab", "ok", "nt"], 20.30))
    put("g03", "c03", m, s)

    # ---------------- g04-g06 the three exercises (12 s each)
    m, s = exercise_scene("g04", 20.50, 32.50, 1, "GOBLET", "SQUAT", ["quads", "core", "shoulders"], ["glutes", "lowback"],
                          ["Peha depan (quad)", "Punggung (glute)", "Core"])
    put("g04", "c04", m, s)
    m, s = exercise_scene("g05", 32.50, 44.50, 2, "KETTLEBELL", "SWING", ["core", "shoulders"], ["glutes", "hams", "lowback"],
                          ["Punggung (glute)", "Hamstring", "Core &amp; belakang"])
    put("g05", "c05", m, s)
    m, s = exercise_scene("g06", 44.50, 56.50, 3, "KETTLEBELL", "HALOS", ["shoulders", "core", "obliques"], ["traps", "shoulders", "triceps"],
                          ["Bahu", "Lengan (trisep)", "Core"])
    put("g06", "c06", m, s)

    # ---------------- g07 USP: soft material
    m = hl_block("g07", "SOFT KETTLEBELL", "MATERIAL", "LEMBUT")
    s = popin("s", 56.70, 0.6) + slam("t1", 56.90, 1.5) + slam("t2", 57.15, 1.4) + out(["s", "t1", "t2"], 59.82)
    put("g07", "c07", m, s)

    # ---------------- g08 USP: drop test (hits at 60.70 s and 64.15 s)
    m = (hl_block("g08", "TERJATUH?", "TAK PECAH", "", sub_cls="yellow").replace('<div id="g08-t2" class="hd h150 g"></div>', "")
         + "\n" + hl_block("g08b", "TERKENA KAKI?", "TAK SAKIT", "", top=600, sub_cls="pink").replace('<div id="g08b-t2" class="hd h150 g"></div>', ""))
    s = (popin("s", 60.20, 0.6) + slam("t1", 60.70, 1.6)
         + '      tl.fromTo("#g08b-s", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.42, ease: "back.out(2.2)" }, T(61.95));\n'
         + '      tl.fromTo("#g08b-t1", { opacity: 0, scale: 1.6 }, { opacity: 1, scale: 1, duration: 0.32, ease: "expo.out" }, T(62.20));\n'
         + '      tl.fromTo("#g08b-t1", { scale: 1 }, { scale: 1.1, duration: 0.08, yoyo: true, repeat: 1, ease: "power2.out", immediateRender: false }, T(64.15));\n'
         + '      tl.to([q("s"), q("t1"), "#g08b-s", "#g08b-t1"], { opacity: 0, duration: 0.12 }, T(64.46));\n')
    put("g08", "c08", m, s)

    # ---------------- g09 CTA: calendar 2026 -> 2027, question, white card
    cal = f"""<svg width="170" height="170" viewBox="0 0 170 170">
          <rect x="8" y="22" width="154" height="140" rx="18" fill="#fff" stroke="{INK}" stroke-width="7"/>
          <path d="M8 40 Q8 22 26 22 H144 Q162 22 162 40 V62 H8 Z" fill="{PINK}" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>
          <rect x="42" y="6" width="14" height="32" rx="7" fill="{INK}"/><rect x="114" y="6" width="14" height="32" rx="7" fill="{INK}"/>
          <text id="g09-y6" x="85" y="136" text-anchor="middle" font-family="Anton" font-size="58" fill="{INK}">2026</text>
          <text id="g09-y7" x="85" y="136" text-anchor="middle" font-family="Anton" font-size="58" fill="{PINK}" opacity="0">2027</text>
        </svg>"""
    m = f"""    <div class="row" style="top: 296px; left: 120px; width: 840px; gap: 24px; align-items: center;" data-layout-allow-safe-zone>
      <div id="g09-cal" style="opacity:0;">{cal}</div>
      <div style="display:flex; flex-direction:column;">
        <div id="g09-t1" class="hd h150">2027 NAK</div>
        <div id="g09-t2" class="hd h150 y">UPGRADE</div>
      </div>
    </div>
    <div class="col" style="top: 466px; left: 120px; width: 840px;" data-layout-allow-safe-zone>
      <div id="g09-t3" class="hd h150 p">BODY?</div>
    </div>
    <div class="row" style="top: 600px; left: 120px; width: 840px;">
      <div id="g09-card" style="opacity:0; background:#fff; border: 6px solid {INK}; border-radius: 30px; padding: 16px 34px 20px;
           box-shadow: 0 12px 0 {INK}; display:flex; flex-direction:column; align-items:flex-start;">
        <div class="blk pink" style="opacity:1; font-size: 47px; box-shadow:none; border-width: 4px;">START BERSENAM</div>
        <div class="hd" style="opacity:1; font-size: 100px; color:{INK}; -webkit-text-stroke:0; text-shadow:none; margin-top: 6px;">SEKARANG!</div>
      </div>
    </div>"""
    s = (popin("cal", 64.80, 0.4)
         + '      tl.to(q("y6"), { opacity: 0, y: -20, duration: 0.18, ease: "power2.in" }, T(65.30));\n'
         + '      tl.fromTo(q("y7"), { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.25, ease: "back.out(2)" }, T(65.45));\n'
         + '      tl.fromTo(q("cal"), { rotation: 0 }, { rotation: -8, duration: 0.12, yoyo: true, repeat: 1, ease: "power2.out" }, T(65.45));\n'
         + slam("t1", 65.60) + slam("t2", 65.85, 1.4) + slam("t3", 66.10, 1.5)
         + popin("card", 66.90, 0.3, 0.5)
         + '      tl.fromTo(q("card"), { scale: 1 }, { scale: 1.06, duration: 0.14, yoyo: true, repeat: 3, ease: "power2.out", immediateRender: false }, T(68.20));\n')
    put("g09", "c09", m, s)
    return files



# ---------------------------------------------------------------- captions
def captions_file(groups):
    rows = []
    for gi, g in enumerate(groups):
        spans = "".join(
            f'<span id="cw{w["id"][1:]}" class="w{" k" if w["key"] else ""}" data-s="{w["start"]}" data-e="{w["end"]}">{w["text"]}</span> '
            for w in g)
        rows.append(f'    <div id="cg{gi}" class="cg" data-s="{g[0]["start"]}" data-e="{g[-1]["end"]}"><div class="cl">{spans.strip()}</div></div>')
    css = FONTS + f"""
#root {{ position: absolute; inset: 0; pointer-events: none; }}
.cg {{ position: absolute; left: 0; right: 0; top: 1150px; display: flex; justify-content: center; opacity: 0; overflow: visible; }}
.cl {{ font-family: 'Anton', sans-serif; font-size: {CAPTION}px; line-height: 1.1; text-transform: uppercase;
      text-align: center; color: #fff; -webkit-text-stroke: 6px {INK}; paint-order: stroke fill;
      letter-spacing: 1px; white-space: nowrap; text-shadow: 0 6px 0 rgba(0,0,0,.45); }}
.w {{ display: inline-block; margin: 0 5px; }}
.w.k {{ color: {GREEN}; }}
"""
    return f"""<template>
  <style>{css}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}" data-layout-allow-safe-zone>
{chr(10).join(rows)}
  </div>
  <script>
    (function () {{
      // Each group: in at its first word, hard kill after its last word (or when the next group starts).
      // Active word turns yellow; keywords stay neon green and pop while spoken.
      const tl = gsap.timeline({{ paused: true }});
      const groups = Array.from(document.querySelectorAll("[data-composition-id=captions] .cg"));
      groups.forEach((g, i) => {{
        const s = parseFloat(g.dataset.s), e = parseFloat(g.dataset.e);
        const next = groups[i + 1] ? parseFloat(groups[i + 1].dataset.s) : Infinity;
        const tIn = Math.max(0.05, s - 0.06);
        const tOut = Math.min(e + 0.45, next - 0.04);
        tl.fromTo(g, {{ opacity: 0, scale: 0.86 }}, {{ opacity: 1, scale: 1, duration: 0.1, ease: "back.out(2)" }}, tIn);
        tl.set(g, {{ opacity: 0, visibility: "hidden" }}, tOut);
        g.querySelectorAll(".w").forEach((w) => {{
          const ws = parseFloat(w.dataset.s), we = Math.min(parseFloat(w.dataset.e), tOut - 0.02);
          if (w.classList.contains("k")) {{
            tl.fromTo(w, {{ scale: 1 }}, {{ scale: 1.08, duration: 0.08, ease: "power2.out" }}, ws);
            tl.to(w, {{ scale: 1, duration: 0.12, ease: "power2.in" }}, Math.max(ws + 0.09, we - 0.06));
          }} else {{
            tl.set(w, {{ color: "{YELLOW}" }}, ws);
            tl.set(w, {{ color: "#ffffff" }}, Math.max(ws + 0.05, we));
          }}
        }});
      }});
      window.__timelines["captions"] = tl;
    }})();
  </script>
</template>
"""


def fx_file():
    lines = []
    for i, t in enumerate(CUTS):
        ir = "" if i == 0 else ", immediateRender: false"
        lines.append(f'      tl.fromTo("#fx-flash", {{ opacity: 0 }}, {{ opacity: 0.92, duration: 0.034, ease: "none"{ir} }}, {t - 0.034:.3f});')
        lines.append(f'      tl.to("#fx-flash", {{ opacity: 0, duration: 0.2, ease: "power2.out" }}, {t:.3f});')
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    #fx-flash {{ position: absolute; inset: 0; background: #ffffff; opacity: 0; }}
    #fx-vig {{ position: absolute; inset: 0; background: radial-gradient(ellipse 75% 60% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%); }}
    #fx-bar {{ position: absolute; left: 0; top: 0; width: {W}px; height: 12px; background: rgba(0,0,0,.35); }}
    #fx-fill {{ position: absolute; left: 0; top: 0; width: {W}px; height: 12px; transform-origin: 0 50%;
               background: linear-gradient(90deg, {PINK}, {GREEN}); }}
  </style>
  <div id="root" data-composition-id="fx" data-width="{W}" data-height="{H}" data-layout-ignore>
    <div id="fx-vig"></div>
    <div id="fx-bar"><div id="fx-fill"></div></div>
    <div id="fx-flash"></div>
  </div>
  <script>
    (function () {{
      // White flash on every cut: 2 frames up, 0.2 s down.
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(lines)}
      tl.fromTo("#fx-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {DUR}, ease: "none" }}, 0);
      window.__timelines["fx"] = tl;
    }})();
  </script>
</template>
"""


# ---------------------------------------------------------------- sound effects
# No voiceover, so effects carry the sound; still kept soft.
SFX_VOL = {"whoosh": 0.14, "pop": 0.18, "ding": 0.12, "impact": 0.16, "cha-ching": 0.14, "riser": 0.10, "zap": 0.12}
PEAK = {"whoosh-a": 0.31, "whoosh-b": 0.25, "whoosh-c": 0.40, "pop-a": 0.0, "pop-b": 0.0, "ding": 0.0,
        "impact": 0.0, "cha-ching": 0.0, "riser": 1.57, "zap": 0.0}
SFX = [
    ("impact", 0.00), ("impact", 0.35), ("pop-a", 0.55), ("zap", 1.00), ("whoosh-b", 2.45), ("pop-b", 2.60), ("ding", 3.10),
    ("whoosh-a", 5.50), ("pop-a", 5.70), ("pop-b", 5.85), ("whoosh-c", 6.10), ("pop-a", 6.60), ("pop-b", 7.05), ("pop-a", 7.55),
    ("pop-b", 7.95), ("pop-a", 8.35), ("ding", 9.70),
    ("whoosh-a", 13.50), ("pop-a", 13.70), ("pop-b", 13.85), ("riser", 15.80), ("pop-a", 16.30),
    ("whoosh-a", 20.50), ("pop-a", 20.70), ("impact", 20.90), ("whoosh-c", 23.30), ("pop-a", 23.75), ("pop-b", 23.97), ("pop-a", 24.19),
    ("whoosh-a", 32.50), ("pop-a", 32.70), ("impact", 32.90), ("whoosh-c", 35.30), ("pop-a", 35.75), ("pop-b", 35.97), ("pop-a", 36.19),
    ("whoosh-a", 44.50), ("pop-a", 44.70), ("impact", 44.90), ("whoosh-c", 47.30), ("pop-a", 47.75), ("pop-b", 47.97), ("pop-a", 48.19),
    ("whoosh-b", 56.50), ("pop-a", 56.70), ("impact", 56.90),
    ("pop-b", 60.20), ("impact", 60.70), ("pop-a", 61.95), ("pop-b", 62.20), ("impact", 64.15),
    ("whoosh-c", 64.60), ("pop-a", 64.80), ("zap", 65.45), ("impact", 65.60), ("pop-b", 66.90), ("cha-ching", 68.20),
]
REPS_SFX = [25.15, 26.90, 28.65, 30.30, 32.05, 37.50, 39.05, 40.60, 42.15, 43.75, 48.50, 50.80, 53.00, 55.30]
SFX += [("pop-a" if i % 2 == 0 else "pop-b", t) for i, t in enumerate(REPS_SFX)]
SHAKES = [("#z01", 0.35), ("#z08", 60.70), ("#z08", 64.15)]  # hook impact + drop-test hits


def wav_len(name):
    import wave
    with wave.open(os.path.join(ROOT, "assets", "sfx", name + ".wav")) as w:
        return w.getnframes() / w.getframerate()


def index_file(files):
    vids, hosts, sfx_tags, zooms = [], [], [], []
    for i, c in enumerate(CLIPS):
        d = c["end"] - c["start"]
        audio = 'muted' if c["music"] else f'data-has-audio="true" data-volume="{c.get("vol", 0.3)}"'
        vids.append(f'''      <div id="z{c["id"][1:]}" class="vwrap" style="z-index: {i + 1};">
        <video id="{c["id"]}" class="clip" src="assets/footage/{c["id"]}.mp4" data-start="{c["start"]}" data-duration="{d:.4f}"
               data-media-start="0" data-track-index="0" playsinline {audio}></video>
      </div>''')
        z = f'#z{c["id"][1:]}'
        zooms.append(f'      tl.fromTo("{z}", {{ scale: 1.18 }}, {{ scale: 1.04, duration: 0.35, ease: "expo.out" }}, {c["start"]});')
        zooms.append(f'      tl.fromTo("{z}", {{ scale: 1.04 }}, {{ scale: 1.10, duration: {d - 0.35:.3f}, ease: "none", immediateRender: false }}, {c["start"] + 0.35:.3f});')
    for el, t in SHAKES:
        zooms.append(f'      tl.to("{el}", {{ x: 18, y: -8, duration: 0.035, ease: "none" }}, {t}).to("{el}", {{ x: -14, y: 6, duration: 0.05, ease: "none" }})'
                     f'.to("{el}", {{ x: 8, y: -3, duration: 0.05, ease: "none" }}).to("{el}", {{ x: 0, y: 0, duration: 0.06, ease: "power2.out" }});')
    for sid, (st, du, _) in files.items():
        hosts.append(f'''      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html"
           data-start="{st}" data-duration="{du:.4f}" data-track-index="1" data-track-kind="graphics"
           data-width="{W}" data-height="{H}" style="z-index: 20;"></div>''')
    lane_end = {}
    for n, (name, t) in enumerate(SFX):
        kind = "cha-ching" if name.startswith("cha") else name.split("-")[0]
        start = max(0.0, round(t - PEAK[name] + 1 / FPS, 3)) if t > 0 else 0.0
        length = wav_len(name)
        lane = 4
        while lane_end.get(lane, -1) > start:
            lane += 1
        lane_end[lane] = start + length
        sfx_tags.append(f'      <audio id="sfx{n:02d}" class="clip" src="assets/sfx/{name}.wav" data-start="{start}" '
                        f'data-duration="{length:.3f}" data-track-index="{lane}" data-volume="{SFX_VOL[kind]}"></audio>')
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
      .vwrap {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; overflow: hidden; transform-origin: 50% 45%; }}
      .vwrap video {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-fps="{FPS}"
         data-width="{W}" data-height="{H}">
      <!-- Footage: 9 cuts, original sound levelled to -57 LUFS. No voiceover, no music. -->
{chr(10).join(vids)}

      <!-- One graphics overlay per cut -->
{chr(10).join(hosts)}

      <!-- White flash on every cut, vignette, progress bar -->
      <div id="fx" data-composition-id="fx" data-composition-src="compositions/fx.html"
           data-start="0" data-duration="{DUR}" data-track-index="3" data-track-kind="graphics"
           data-width="{W}" data-height="{H}" style="z-index: 40;"></div>

      <!-- Synthesised sound effects (tools/sfx.py) -->
{chr(10).join(sfx_tags)}
    </div>
    <script>
      // Zoom 1.18 -> 1.04 at the head of every clip, then a slow push; shake on the hook and drop-test hits.
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(zooms)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


TEXT_SCALE = 0.8   # 11 Dec 2026: every text size 20 % smaller (font sizes + text outlines)


def shrink_text(html):
    import re
    f = lambda m: f"{m.group(1)}{round(float(m.group(2)) * TEXT_SCALE, 1):g}{m.group(3)}"
    html = re.sub(r"(font-size:\s*)([\d.]+)(px)", f, html)
    html = re.sub(r'(font-size=")([\d.]+)(")', f, html)
    html = re.sub(r"(-webkit-text-stroke(?:-width)?:\s*)([\d.]+)(px)", f, html)
    return html


if __name__ == "__main__":
    groups = script_groups()
    os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
    files = scenes()
    for sid, (_, _, html) in files.items():
        open(os.path.join(ROOT, "compositions", sid + ".html"), "w").write(shrink_text(html))
    open(os.path.join(ROOT, "compositions", "fx.html"), "w").write(fx_file())
    open(os.path.join(ROOT, "index.html"), "w").write(index_file(files))
    print(f"{len(files)} scenes, {len(SFX)} sfx, {DUR}s")
