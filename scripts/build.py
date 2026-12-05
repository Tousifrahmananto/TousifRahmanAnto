"""Draws the profile artwork. Text is converted to paths so GitHub renders the real fonts.
Run from anywhere: python scripts/build.py <folder holding the portfolio's .woff2 fonts>"""
import sys, xml.dom.minidom
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT.parent.parent / "public/fonts")
serif = TTFont(FONTS / "instrument-serif.woff2")
def sans_at(w):
    return instantiateVariableFont(TTFont(FONTS / "dm-sans.woff2"), {a.axisTag: (w if a.axisTag == "wght" else a.defaultValue) for a in TTFont(FONTS / "dm-sans.woff2")["fvar"].axes})
FACES = {"serif": serif, "sans": sans_at(400), "bold": sans_at(600)}

THEMES = {
    "light": dict(bg="#f8f9fc", ink="#1c2027", muted="#626976", line="#d9dee7", accent="#2357e8"),
    "dark": dict(bg="#12151b", ink="#eef0f5", muted="#9aa2b1", line="#2b313d", accent="#97b5ff"),
}
W = 880

def text(s, x, y, size, face="sans", fill="ink", anchor="start", track=0.0, cls="", style=""):
    f = FACES[face]
    glyphs, cmap, upm = f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm
    out, adv = [], 0
    for ch in s:
        name = cmap[ord(ch)]  # KeyError = the font lacks this character
        pen = SVGPathPen(glyphs)
        glyphs[name].draw(pen)
        if pen.getCommands():
            out.append(f'<path transform="translate({adv:.0f} 0)" d="{pen.getCommands()}"/>')
        adv += glyphs[name].width + track * upm
    k = size / upm
    width = adv * k
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    return f'<g class="{cls}" style="{style}"><g class="f-{fill}" transform="translate({x:.1f} {y}) scale({k:.5f} {-k:.5f})">{"".join(out)}</g></g>'

def line(x1, y1, x2, y2, stroke="line", w=1, extra=""):
    return f'<path d="M{x1} {y1}L{x2} {y2}" class="s-{stroke}" stroke-width="{w}" fill="none" {extra}/>'

def box(x, y, w, h, stroke="line", extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" class="s-{stroke}" fill="none" {extra}/>'

def svg(name, h, label, body, css=""):
    for theme, c in THEMES.items():
        colors = "".join(f".f-{k}{{fill:{v}}}.s-{k}{{stroke:{v}}}" for k, v in c.items())
        # Resting state is the finished picture, so reduced motion only has to switch animation off.
        doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{label}">'
               f'<style>{colors}{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
               f'<rect width="{W}" height="{h}" rx="3" class="f-bg s-line"/>{body}</svg>')
        xml.dom.minidom.parseString(doc)  # self-check: fail the build on malformed output
        (ROOT / "assets" / f"{name}-{theme}.svg").write_text(doc, encoding="utf-8")

def appear(name, start, loop=9):
    """Hidden until `start` percent of the loop, then visible until the loop ends."""
    return f"@keyframes {name}{{0%,{start}%{{opacity:0}}{start+4}%,95%{{opacity:1}}100%{{opacity:0}}}}.{name}{{animation:{name} {loop}s linear infinite}}"

# ---- hero: a request travelling through the stack he builds
nodes = [(60, "Browser"), (250, "API"), (440, "Auth"), (630, "Database"), (820, "200 OK")]
b = text("Dhaka, Bangladesh", 40, 54, 20, fill="muted") + text("Open to junior roles", 840, 54, 20, "bold", "accent", "end")
b += line(40, 76, 840, 76)
b += text("Tousif Rahman", 34, 190, 128, "serif", track=-0.02, cls="rise")
b += text("Anto", 34, 298, 128, "serif", track=-0.02, cls="rise", style="animation-delay:.12s")
b += text("Backend and", 840, 262, 24, fill="muted", anchor="end") + text("full-stack engineer", 840, 294, 24, fill="muted", anchor="end")
b += line(40, 332, 840, 332) + line(60, 380, 820, 380)
b += '<path d="M60 380H820" class="s-accent trace" stroke-width="2" pathLength="100"/>'
for i, (x, n) in enumerate(nodes):
    b += f'<circle cx="{x}" cy="380" r="6" class="f-bg s-accent" stroke-width="2"/>'
    b += f'<circle cx="{x}" cy="380" r="3" class="f-accent hit" style="animation-delay:{i*0.8:.1f}s"/>'
    b += text(n, x, 418, 19, "bold" if i == 4 else "sans", "ink" if i == 4 else "muted", "start" if i == 0 else "end" if i == 4 else "middle")
svg("hero", 444, "Tousif Rahman Anto, backend and full-stack engineer in Dhaka, open to junior roles", b,
    "@keyframes rise{from{opacity:0;transform:translateY(14px)}}.rise{animation:rise .8s cubic-bezier(.23,1,.32,1) both}"
    ".trace{stroke-dasharray:100;animation:run 6s linear infinite}@keyframes run{0%{stroke-dashoffset:100}53%,92%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}"
    ".hit{animation:hit 6s linear infinite both}@keyframes hit{0%{opacity:0}3%,78%{opacity:1}88%,100%{opacity:0}}")

def plate(title, sub1, sub2):
    return text(title, 36, 84, 54, "serif", track=-0.015) + text(sub1, 38, 130, 20, fill="muted") + text(sub2, 38, 158, 20, fill="muted") + line(416, 30, 416, 210)

# ---- CodeSwitch: providers fail, the rule engine answers
b, css = plate("CodeSwitch", "Converts code across five", "languages. It still answers"), ""
b += text("when every model is down.", 38, 186, 20, fill="muted")
for i, (n, note) in enumerate([("Groq", "rate limited"), ("OpenAI", "timed out"), ("Gemini", "offline")]):
    y = 62 + i * 40
    b += text(n, 456, y, 22) + text(note, 844, y, 18, fill="muted", anchor="end", cls=f"a{i}")
    b += f'<g class="a{i}">{line(452, y-7, 462+[48,72,70][i], y-7, "muted", 1.5)}</g>'
    css += appear(f"a{i}", 12 + i * 18)
b += f'<g class="ok">{box(446, 168, 406, 40, "accent")}{text("Rule-based engine", 460, 195, 22, "bold", "accent")}{text("responds", 838, 195, 18, fill="accent", anchor="end")}</g>'
svg("codeswitch", 240, "CodeSwitch: when Groq, OpenAI and Gemini fail, a rule-based engine responds", b, css + appear("ok", 66))

# ---- MediPay: partial payments fill an invoice, the duplicate is refused
b, css = plate("MediPay", "Hospital billing with partial", "payments. A repeated notice"), ""
b += text("never settles an invoice twice.", 38, 186, 20, fill="muted")
b += text("Invoice", 456, 66, 22) + text("paid in parts", 844, 66, 18, fill="muted", anchor="end") + box(456, 86, 388, 34)
for i, (x, w) in enumerate([(459, 150), (612, 105), (720, 121)]):
    b += f'<rect x="{x}" y="89" width="{w}" height="28" class="f-accent p{i}" opacity="{[1,.75,.5][i]}"/>'
    css += f".p{i}{{transform-origin:{x}px 0;animation:p{i} 9s cubic-bezier(.23,1,.32,1) infinite}}@keyframes p{i}{{0%,{8+i*18}%{{transform:scaleX(0)}}{18+i*18}%,95%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}"
b += text("Settled once", 456, 156, 20, "bold", cls="ok") + f'<g class="dup">{text("Same transaction again: ignored", 456, 192, 18, fill="muted")}</g>'
svg("medipay", 240, "MediPay: three partial payments settle an invoice and a duplicate notification is ignored", b, css + appear("ok", 56) + appear("dup", 70))

# ---- AFK: a bracket that advances its winners
b, css = plate("AFK Arena", "Esports tournaments with", "automatic brackets and live"), ""
b += text("updates over Socket.IO.", 38, 186, 20, fill="muted")
ys = [48, 94, 146, 192]
for y, t in zip(ys, ["Team A", "Team B", "Team C", "Team D"]):
    b += text(t, 456, y + 6, 20) + line(540, y, 590, y)
def path(d, cls): return f'<path d="{d}" fill="none" class="s-line"/><path d="{d}" fill="none" pathLength="100" stroke-width="2.5" class="s-accent {cls}"/>'
b += path("M540 48H590V71H690", "w1") + path("M540 192H590V169H690", "w1") + line(590, 71, 590, 94) + line(590, 146, 590, 169)
b += path("M690 71V120H770", "w2") + line(690, 120, 690, 169)
b += f'<g class="champ">{text("Winner", 844, 126, 20, "bold", "accent", "end")}</g>'
for n, s in [("w1", 10), ("w2", 40)]:
    css += f".{n}{{stroke-dasharray:100;animation:{n} 9s ease-in-out infinite}}@keyframes {n}{{0%,{s}%{{stroke-dashoffset:100;opacity:0}}{s+1}%{{opacity:1}}{s+24}%,95%{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}}}"
svg("afk", 240, "AFK Arena: a four team bracket advancing to a winner", b, css + appear("champ", 62))

# ---- Archive: per-user paths, the stranger is turned away
b = plate("The Archive", "A private PDF vault where", "every file stays scoped to") + text("the person who owns it.", 38, 186, 20, fill="muted")
b += text("users / you /", 456, 66, 22)
for i, n in enumerate(["thesis.pdf", "resume.pdf"]):
    b += line(468, 80, 468, 100 + i*34) + line(468, 100 + i*34, 486, 100 + i*34) + text(n, 496, 106 + i*34, 20, fill="muted")
b += f'<g class="ok">{text("owner: 200", 844, 123, 20, "bold", "accent", "end")}</g>' + line(456, 164, 844, 164)
b += f'<g class="no">{text("someone else asks", 456, 198, 20, fill="muted")}{text("refused", 844, 198, 20, "bold", anchor="end")}</g>'
svg("archive", 240, "The Archive: the owner can read their files and anyone else is refused", b, appear("ok", 16) + appear("no", 48))

# ---- Physics: a ball bouncing to rest
b = text("Game Physics Lab", 36, 84, 46, "serif", track=-0.015) + text("Try how objects behave in", 38, 130, 20, fill="muted") + text("the browser before rebuilding", 38, 158, 20, fill="muted") + text("them inside a game engine.", 38, 186, 20, fill="muted") + line(416, 30, 416, 210)
trail = "M470 56Q540 56 580 196Q630 40 680 196Q715 110 750 196Q772 160 794 196L840 196"
b += line(446, 207, 852, 207, "muted") + f'<path d="{trail}" fill="none" class="s-line" stroke-width="1.5" stroke-dasharray="3 5"/>'
b += f'<circle r="11" class="f-accent ball"/>'
css = f".ball{{offset-path:path('{trail}');offset-distance:100%;animation:drop 4s linear infinite}}@keyframes drop{{0%{{offset-distance:0%}}85%,100%{{offset-distance:100%}}}}"
svg("physics", 240, "Game Physics Lab: a ball bouncing to rest", b, css)
print("built", len(list((ROOT / "assets").glob("*.svg"))), "files")
