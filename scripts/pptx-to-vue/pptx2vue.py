#!/usr/bin/env python3
"""Convert PowerPoint slides into Vue components containing editable SVG.

Every shape becomes native SVG (paths and <text>), pictures are copied as
separate image files and referenced, EMF drawings are inlined as SVG paths,
OMML equations become LaTeX rendered by KaTeX (SvgMath.vue), and entrance
animations become Slidev v-click groups. The slide title is not drawn; use it
as the Markdown heading. Text is set in the course font (Exo 2) and wrapped
with its metrics.

usage (from the repository root):
  python3 scripts/pptx-to-vue/pptx2vue.py deck.pptx \
      --components slides/lecture-6/components/architectures \
      --assets slides/lecture-6/assets/architectures \
      2=CnnIntro 3=CnnMlpLimits ...

Requires Python 3 with Pillow. Prints a JSON summary (title, notes, clicks).
SvgMath.vue must exist in the components directory (copy it from an existing one).
"""
import colorsys
import html
import json
import math
import os
import re
import shutil
import sys
import unicodedata
import xml.etree.ElementTree as ET
from PIL import Image, ImageFont

NS = {
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'mc': 'http://schemas.openxmlformats.org/markup-compatibility/2006',
    'a14': 'http://schemas.microsoft.com/office/drawing/2010/main',
    'm': 'http://schemas.openxmlformats.org/officeDocument/2006/math',
}
def q(tag):
    pre, local = tag.split(':')
    return '{%s}%s' % (NS[pre], local)

EMU_PX = 9525.0
def px(v):
    return float(v) / EMU_PX
def fmt(v):
    s = ('%.2f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s

FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts')
_font_cache = {}
def font(size_px, bold=False, italic=False, mono=False):
    key = (round(size_px * 4), bold, italic, mono)
    if key not in _font_cache:
        if mono:
            f = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf', max(1, key[0]))
        else:
            path = 'Exo2-Italic-VariableFont_wght.ttf' if italic else 'Exo2-VariableFont_wght.ttf'
            f = ImageFont.truetype(os.path.join(FONT_DIR, path), max(1, key[0]))
            try:
                f.set_variation_by_axes([700 if bold else 400])
            except Exception:
                pass
        _font_cache[key] = f
    return _font_cache[key]
def text_width(s, size_px, bold=False, italic=False, mono=False):
    if not s:
        return 0.0
    return font(size_px, bold, italic, mono).getlength(s) / 4.0

# Exo 2 vertical metrics (relative to font size)
_m = ImageFont.truetype(os.path.join(FONT_DIR, 'Exo2-VariableFont_wght.ttf'), 1000).getmetrics()
ASC, DESC = _m[0] / 1000.0, _m[1] / 1000.0


# ---------------------------------------------------------------- package
class Package:
    def __init__(self, root):
        self.root = root
        self.cache = {}

    def path(self, rel):
        return os.path.normpath(os.path.join(self.root, rel))

    def xml(self, rel):
        p = self.path(rel)
        if p not in self.cache:
            self.cache[p] = ET.parse(p).getroot()
        return self.cache[p]

    def rels(self, part):
        d, f = os.path.split(part)
        rp = os.path.join(d, '_rels', f + '.rels')
        out = {}
        if os.path.exists(self.path(rp)):
            for r in ET.parse(self.path(rp)).getroot():
                tgt = r.get('Target')
                if r.get('TargetMode') != 'External':
                    tgt = os.path.normpath(os.path.join(d, tgt))
                out[r.get('Id')] = (r.get('Type').split('/')[-1], tgt)
        return out

    def slide_parts(self):
        pres = self.xml('ppt/presentation.xml')
        rels = self.rels('ppt/presentation.xml')
        return [rels[s.get(q('r:id'))][1] for s in pres.find(q('p:sldIdLst'))]


# ---------------------------------------------------------------- colors
PRESET = {'black': '000000', 'white': 'FFFFFF', 'red': 'FF0000', 'green': '008000',
          'blue': '0000FF', 'yellow': 'FFFF00', 'gray': '808080', 'orange': 'FFA500'}

def apply_mods(rgb, el):
    r, g, b = [int(rgb[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    alpha = 1.0
    for m in el:
        tag = m.tag.split('}')[1]
        v = int(m.get('val', '0')) / 100000.0
        if tag in ('lumMod', 'lumOff', 'satMod'):
            h, l, s = colorsys.rgb_to_hls(r, g, b)
            if tag == 'lumMod':
                l *= v
            elif tag == 'lumOff':
                l += v
            else:
                s *= v
            l = min(max(l, 0), 1)
            s = min(max(s, 0), 1)
            r, g, b = colorsys.hls_to_rgb(h, l, s)
        elif tag == 'tint':
            r, g, b = [c + (1 - c) * (1 - v) for c in (r, g, b)]
        elif tag == 'shade':
            r, g, b = [c * v for c in (r, g, b)]
        elif tag == 'alpha':
            alpha = v
    hexs = ''.join('%02X' % int(round(min(max(c, 0), 1) * 255)) for c in (r, g, b))
    return hexs, alpha


class Theme:
    def __init__(self, el, clrmap):
        self.colors = {}
        cs = el.find('.//' + q('a:clrScheme'))
        for c in cs:
            name = c.tag.split('}')[1]
            v = c[0]
            self.colors[name] = v.get('lastClr') if v.tag == q('a:sysClr') else v.get('val')
        self.clrmap = clrmap
        fs = el.find('.//' + q('a:fmtScheme'))
        self.fills = list(fs.find(q('a:fillStyleLst')))
        self.lines = list(fs.find(q('a:lnStyleLst')))
        self.effects = list(fs.find(q('a:effectStyleLst')))

    def color(self, el, ph=None):
        """Resolve a color element (srgbClr, schemeClr, ...) to (hex, alpha)."""
        if el is None:
            return None
        tag = el.tag.split('}')[1]
        if tag == 'srgbClr':
            base = el.get('val')
        elif tag == 'sysClr':
            base = el.get('lastClr') or 'FFFFFF'
        elif tag == 'prstClr':
            base = PRESET.get(el.get('val'), '000000')
        elif tag == 'scrgbClr':
            base = ''.join('%02X' % int(int(el.get(k)) / 100000 * 255) for k in 'rgb')
        elif tag == 'schemeClr':
            v = el.get('val')
            if v == 'phClr':
                if ph is None:
                    return None
                base, a0 = ph
                hexs, alpha = apply_mods(base, el)
                return hexs, alpha * a0
            v = self.clrmap.get(v, v)
            base = self.colors.get(v, '000000')
        else:
            return None
        return apply_mods(base, el)

    def color_of(self, parent, ph=None):
        """Color from a container element like solidFill."""
        if parent is None or len(parent) == 0:
            return None
        return self.color(parent[0], ph)


def css_color(c):
    if c is None:
        return 'none', 1
    return '#' + c[0].lower(), c[1]


# ---------------------------------------------------------------- text styles
class Lvl:
    """Merged paragraph-level properties."""
    def __init__(self):
        self.attrs = {}
        self.children = {}
        self.rattrs = {}
        self.rchildren = {}

    def merge(self, el):
        if el is None:
            return
        self.attrs.update(el.attrib)
        for c in el:
            tag = c.tag.split('}')[1]
            if tag == 'defRPr':
                self.merge_r(c)
            elif tag in ('buNone', 'buChar', 'buAutoNum', 'buBlip'):
                for k in ('buNone', 'buChar', 'buAutoNum', 'buBlip'):
                    self.children.pop(k, None)
                self.children[tag] = c
            else:
                self.children[tag] = c

    def merge_r(self, el):
        if el is None:
            return
        self.rattrs.update(el.attrib)
        for c in el:
            tag = c.tag.split('}')[1]
            if tag in ('solidFill', 'noFill', 'gradFill'):
                for k in ('solidFill', 'noFill', 'gradFill'):
                    self.rchildren.pop(k, None)
            self.rchildren[tag] = c

    def copy(self):
        n = Lvl()
        n.attrs = dict(self.attrs)
        n.children = dict(self.children)
        n.rattrs = dict(self.rattrs)
        n.rchildren = dict(self.rchildren)
        return n


def lst_levels(lst):
    """Map level -> element from a lstStyle-like element."""
    out = {}
    if lst is None:
        return out
    for c in lst:
        m = re.match(r'lvl(\d)pPr', c.tag.split('}')[1])
        if m:
            out[int(m.group(1)) - 1] = c
        elif c.tag == q('a:defPPr'):
            out['def'] = c
    return out


# ---------------------------------------------------------------- math
MATH_STYLE = {
    'MATHEMATICAL BOLD ITALIC': ('\\boldsymbol{', '}'),
    'MATHEMATICAL BOLD': ('\\mathbf{', '}'),
    'MATHEMATICAL ITALIC': ('', ''),
    'MATHEMATICAL SANS-SERIF BOLD': ('\\mathbf{', '}'),
}
GREEK = {'alpha', 'beta', 'gamma', 'delta', 'epsilon', 'zeta', 'eta', 'theta', 'iota', 'kappa',
         'lamda', 'mu', 'nu', 'xi', 'omicron', 'pi', 'rho', 'sigma', 'tau', 'upsilon', 'phi',
         'chi', 'psi', 'omega'}
SYMBOLS = {'×': '\\times ', '⋅': '\\cdot ', '→': '\\rightarrow ', '↦': '\\mapsto ', '∑': '\\sum',
           '≈': '\\approx ', '≤': '\\leq ', '≥': '\\geq ', '∈': '\\in ', '·': '\\cdot ',
           '−': '-', '∞': '\\infty ', '{': '\\{', '}': '\\}', '%': '\\%', '#': '\\#', '&': '\\&',
           '_': '\\_', '^': '\\hat{}', '…': '\\dots ', ' ': '\\ ', '\u2061': ''}

def char_tex(ch):
    if ch in SYMBOLS:
        return SYMBOLS[ch]
    if ord(ch) < 128:
        return ch
    name = unicodedata.name(ch, '')
    for style, (pre, post) in MATH_STYLE.items():
        if name.startswith(style + ' '):
            rest = name[len(style) + 1:]
            m = re.match(r'(CAPITAL|SMALL) (\w+)$', rest)
            if m:
                letter = m.group(2)
                if len(letter) == 1:
                    letter = letter if m.group(1) == 'CAPITAL' else letter.lower()
                elif letter.lower() in GREEK:
                    g = letter.lower().replace('lamda', 'lambda')
                    letter = '\\' + (g.capitalize() if m.group(1) == 'CAPITAL' else g) + ' '
                return pre + letter + post if pre else letter
            m = re.match(r'DIGIT (\w+)$', rest)
            if m:
                d = str(['ZERO', 'ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE'].index(m.group(1)))
                return pre + d + post if pre else d
    m = re.match(r'GREEK (CAPITAL|SMALL) LETTER (\w+)$', name)
    if m and m.group(2).lower() in GREEK:
        g = m.group(2).lower().replace('lamda', 'lambda')
        return '\\' + (g.capitalize() if m.group(1) == 'CAPITAL' else g) + ' '
    return ch

def merge_cmds(tex):
    # \boldsymbol{K}\boldsymbol{T} -> \boldsymbol{KT}
    for cmd in ('boldsymbol', 'mathbf'):
        tex = re.sub(r'\\%s\{([^{}]*)\}\\%s\{' % (cmd, cmd), r'\\%s{\1' % cmd, tex)
        tex = re.sub(r'\\%s\{([^{}]*)\}\\%s\{' % (cmd, cmd), r'\\%s{\1' % cmd, tex)
    return tex

def omml(el):
    """OMML element -> LaTeX."""
    if el.tag == q('a14:m'):
        return omml_seq(el)
    tag = el.tag.split('}')[1]
    kids = lambda name: [c for c in el if c.tag == q('m:' + name)]
    one = lambda name: (kids(name) or [None])[0]
    sub = lambda name: omml_seq(one(name)) if one(name) is not None else ''
    if tag in ('oMathPara', 'oMath', 'e', 'num', 'den', 'sub', 'sup', 'fName', 'lim', 'deg'):
        return omml_seq(el)
    if tag == 'r':
        t = ''.join(x.text or '' for x in el.iter(q('m:t')))
        rpr = el.find(q('m:rPr'))
        plain = rpr is not None and (rpr.find(q('m:nor')) is not None or
                                     (rpr.find(q('m:sty')) is not None and rpr.find(q('m:sty')).get(q('m:val')) == 'p'))
        if plain or (len(t) > 1 and t.isascii() and t.isalpha()):
            body = ''.join(SYMBOLS.get(c, c) if c in '{}%#&_' else c for c in t)
            if not body.strip():
                return '\\ '
            return '\\mathrm{%s}' % body.replace(' ', '\\ ')
        return ''.join(char_tex(c) for c in t)
    if tag == 'sSub':
        return '{%s}_{%s}' % (sub('e'), sub('sub'))
    if tag == 'sSup':
        return '{%s}^{%s}' % (sub('e'), sub('sup'))
    if tag == 'sSubSup':
        return '{%s}_{%s}^{%s}' % (sub('e'), sub('sub'), sub('sup'))
    if tag == 'sPre':
        return '{}_{%s}^{%s}{%s}' % (sub('sub'), sub('sup'), sub('e'))
    if tag == 'f':
        return '\\frac{%s}{%s}' % (sub('num'), sub('den'))
    if tag == 'rad':
        deg = sub('deg')
        return '\\sqrt[%s]{%s}' % (deg, sub('e')) if deg else '\\sqrt{%s}' % sub('e')
    if tag == 'd':
        pr = el.find(q('m:dPr'))
        beg, end = '(', ')'
        if pr is not None:
            b = pr.find(q('m:begChr'))
            e = pr.find(q('m:endChr'))
            if b is not None:
                beg = b.get(q('m:val'), '')
            if e is not None:
                end = e.get(q('m:val'), '')
        conv = {'(': '(', ')': ')', '[': '[', ']': ']', '{': '\\{', '}': '\\}', '|': '|', '': '.', '‖': '\\|', '⌈': '\\lceil', '⌉': '\\rceil', '⌊': '\\lfloor', '⌋': '\\rfloor', '〈': '\\langle', '〉': '\\rangle'}
        inner = ','.join(omml_seq(x) for x in kids('e'))
        return '\\left%s %s \\right%s' % (conv.get(beg, beg), inner, conv.get(end, end))
    if tag == 'nary':
        pr = el.find(q('m:naryPr'))
        ch = '∫'
        if pr is not None and pr.find(q('m:chr')) is not None:
            ch = pr.find(q('m:chr')).get(q('m:val'))
        op = {'∑': '\\sum', '∏': '\\prod', '∫': '\\int', '⋃': '\\bigcup', '⋂': '\\bigcap'}.get(ch, ch)
        s, p = sub('sub'), sub('sup')
        return '%s%s%s{%s}' % (op, '_{%s}' % s if s else '', '^{%s}' % p if p else '', sub('e'))
    if tag == 'func':
        name = sub('fName')
        return '%s{%s}' % (name, sub('e'))
    if tag in ('limLow', 'limUpp'):
        return '%s{%s}%s{%s}' % ('\\underset' if tag == 'limLow' else '\\overset', sub('lim'), '', sub('e')) if False else \
            ('\\underset{%s}{%s}' if tag == 'limLow' else '\\overset{%s}{%s}') % (sub('lim'), sub('e'))
    if tag == 'acc':
        pr = el.find(q('m:accPr'))
        ch = pr.find(q('m:chr')).get(q('m:val')) if pr is not None and pr.find(q('m:chr')) is not None else '̂'
        cmd = {'̂': '\\hat', '̃': '\\tilde', '̄': '\\bar', '⃗': '\\vec', '̇': '\\dot'}.get(ch, '\\hat')
        return '%s{%s}' % (cmd, sub('e'))
    if tag == 'bar':
        return '\\overline{%s}' % sub('e')
    if tag == 'groupChr':
        return '\\underbrace{%s}' % sub('e')
    if tag in ('box', 'borderBox', 'phant'):
        return sub('e')
    if tag == 'eqArr':
        return '\\begin{aligned}%s\\end{aligned}' % '\\\\'.join(omml_seq(x) for x in kids('e'))
    if el.tag == q('m:m'):
        rows = [' & '.join(omml_seq(e) for e in r if e.tag == q('m:e')) for r in kids('mr')]
        return '\\begin{matrix}%s\\end{matrix}' % '\\\\'.join(rows)
    if tag.endswith('Pr') or tag == 'ctrlPr':
        return ''
    return omml_seq(el)

def omml_seq(el):
    if el is None:
        return ''
    return merge_cmds(''.join(omml(c) for c in el if not c.tag.endswith('Pr')))

def math_font(el):
    """Font size / color of the first a:rPr inside an OMML element."""
    for r in el.iter(q('a:rPr')):
        return r
    return None


# ---------------------------------------------------------------- geometry
def adj_vals(geom):
    out = {}
    av = geom.find(q('a:avLst')) if geom is not None else None
    if av is not None:
        for gd in av:
            f = gd.get('fmla', '')
            if f.startswith('val '):
                out[gd.get('name')] = float(f[4:])
    return out

def preset_path(prst, w, h, adj):
    """Return (svg path d, closed?) in local coordinates."""
    ss = min(w, h)
    P = lambda pts: 'M' + ' L'.join('%s %s' % (fmt(x), fmt(y)) for x, y in pts) + ' Z'
    if prst in ('rect', 'flowChartProcess') or prst is None:
        return P([(0, 0), (w, 0), (w, h), (0, h)]), True
    if prst == 'roundRect':
        r = ss * adj.get('adj', 16667) / 100000.0
        return ('M%s 0 H%s A%s %s 0 0 1 %s %s V%s A%s %s 0 0 1 %s %s H%s A%s %s 0 0 1 0 %s V%s A%s %s 0 0 1 %s 0 Z' % tuple(
            fmt(v) for v in (r, w - r, r, r, w, r, h - r, r, r, w - r, h, r, r, r, h - r, r, r, r, r))), True
    if prst == 'ellipse':
        rx, ry = w / 2, h / 2
        return 'M0 %s A%s %s 0 1 0 %s %s A%s %s 0 1 0 0 %s Z' % tuple(fmt(v) for v in (ry, rx, ry, w, ry, rx, ry, ry)), True
    if prst == 'rightArrow':
        a1, a2 = adj.get('adj1', 50000), adj.get('adj2', 50000)
        dy = h * a1 / 200000.0
        dx = w - ss * a2 / 100000.0
        return P([(0, h / 2 - dy), (dx, h / 2 - dy), (dx, 0), (w, h / 2), (dx, h), (dx, h / 2 + dy), (0, h / 2 + dy)]), True
    if prst == 'leftArrow':
        a1, a2 = adj.get('adj1', 50000), adj.get('adj2', 50000)
        dy = h * a1 / 200000.0
        dx = ss * a2 / 100000.0
        return P([(w, h / 2 - dy), (dx, h / 2 - dy), (dx, 0), (0, h / 2), (dx, h), (dx, h / 2 + dy), (w, h / 2 + dy)]), True
    if prst == 'downArrow':
        a1, a2 = adj.get('adj1', 50000), adj.get('adj2', 50000)
        dx = w * a1 / 200000.0
        dy = h - ss * a2 / 100000.0
        return P([(w / 2 - dx, 0), (w / 2 + dx, 0), (w / 2 + dx, dy), (w, dy), (w / 2, h), (0, dy), (w / 2 - dx, dy)]), True
    if prst == 'upArrow':
        a1, a2 = adj.get('adj1', 50000), adj.get('adj2', 50000)
        dx = w * a1 / 200000.0
        dy = ss * a2 / 100000.0
        return P([(w / 2 - dx, h), (w / 2 + dx, h), (w / 2 + dx, dy), (w, dy), (w / 2, 0), (0, dy), (w / 2 - dx, dy)]), True
    if prst == 'trapezoid':
        x = ss * adj.get('adj', 25000) / 100000.0
        return P([(0, h), (x, 0), (w - x, 0), (w, h)]), True
    if prst == 'triangle':
        x = w * adj.get('adj', 50000) / 100000.0
        return P([(0, h), (x, 0), (w, h)]), True
    if prst == 'mathMultiply':
        a = ss * adj.get('adj1', 23520) / 100000.0
        # X made of two bars along the diagonals, inset like PowerPoint
        cx, cy = w / 2, h / 2
        ang = math.atan2(h, w)
        L = math.hypot(w, h) * 0.5 - a * 0.9
        pts = []
        def bar(theta):
            ux, uy = math.cos(theta), math.sin(theta)
            vx, vy = -uy, ux
            t = a / 2
            return [(cx - ux * L + vx * t, cy - uy * L + vy * t), (cx + ux * L + vx * t, cy + uy * L + vy * t),
                    (cx + ux * L - vx * t, cy + uy * L - vy * t), (cx - ux * L - vx * t, cy - uy * L - vy * t)]
        return P(bar(ang)) + ' ' + P(bar(-ang)), True
    if prst == 'plus' or prst == 'mathPlus':
        a = ss * adj.get('adj', adj.get('adj1', 25000)) / 100000.0
        return P([(0, h / 2 - a / 2), (w / 2 - a / 2, h / 2 - a / 2), (w / 2 - a / 2, 0), (w / 2 + a / 2, 0),
                  (w / 2 + a / 2, h / 2 - a / 2), (w, h / 2 - a / 2), (w, h / 2 + a / 2), (w / 2 + a / 2, h / 2 + a / 2),
                  (w / 2 + a / 2, h), (w / 2 - a / 2, h), (w / 2 - a / 2, h / 2 + a / 2), (0, h / 2 + a / 2)]), True
    if prst in ('line', 'straightConnector1'):
        return 'M0 0 L%s %s' % (fmt(w), fmt(h)), False
    if prst == 'bentConnector3':
        x1 = w * adj.get('adj1', 50000) / 100000.0
        return 'M0 0 H%s V%s H%s' % (fmt(x1), fmt(h), fmt(w)), False
    if prst == 'bentConnector2':
        return 'M0 0 H%s V%s' % (fmt(w), fmt(h)), False
    if prst == 'curvedConnector3':
        x1 = w * adj.get('adj1', 50000) / 100000.0
        return 'M0 0 C%s 0 %s %s %s %s S%s %s %s %s' % tuple(fmt(v) for v in (x1 / 2, x1, h / 4, x1, h / 2, x1 + (w - x1) / 2, h, w, h)), False
    if prst == 'leftBrace' or prst == 'rightBrace':
        r = min(w, h) * 0.08
        if prst == 'rightBrace':
            return 'M0 0 Q%s 0 %s %s V%s Q%s %s %s %s Q%s %s %s %s V%s Q%s %s 0 %s' % tuple(fmt(v) for v in (
                w / 2, w / 2, r, h / 2 - r, w / 2, h / 2, w, h / 2, w / 2, h / 2, w / 2, h / 2 + r, h - r, w / 2, h, h)), False
        return 'M%s 0 Q%s 0 %s %s V%s Q%s %s 0 %s Q%s %s %s %s V%s Q%s %s %s %s' % tuple(fmt(v) for v in (
            w, w / 2, w / 2, r, h / 2 - r, w / 2, h / 2, h / 2, w / 2, h / 2, w / 2, h / 2 + r, h - r, w / 2, h, w, h)), False
    print('  ! unsupported preset geometry', prst, file=sys.stderr)
    return P([(0, 0), (w, 0), (w, h), (0, h)]), True

def cust_path(geom, w, h):
    out = []
    closed = False
    for path in geom.iter(q('a:path')):
        pw = float(path.get('w', 0)) or None
        ph = float(path.get('h', 0)) or None
        sx = w / pw if pw else 1 / EMU_PX
        sy = h / ph if ph else 1 / EMU_PX
        cur = (0, 0)
        for c in path:
            tag = c.tag.split('}')[1]
            pts = [(float(p.get('x')) * sx, float(p.get('y')) * sy) for p in c.findall(q('a:pt'))]
            if tag == 'moveTo':
                out.append('M%s %s' % (fmt(pts[0][0]), fmt(pts[0][1])))
                cur = pts[0]
            elif tag == 'lnTo':
                out.append('L%s %s' % (fmt(pts[0][0]), fmt(pts[0][1])))
                cur = pts[0]
            elif tag == 'cubicBezTo':
                out.append('C' + ' '.join('%s %s' % (fmt(x), fmt(y)) for x, y in pts))
                cur = pts[-1]
            elif tag == 'quadBezTo':
                out.append('Q' + ' '.join('%s %s' % (fmt(x), fmt(y)) for x, y in pts))
                cur = pts[-1]
            elif tag == 'arcTo':
                wr = float(c.get('wR')) * sx
                hr = float(c.get('hR')) * sy
                st = float(c.get('stAng')) / 60000.0
                sw = float(c.get('swAng')) / 60000.0
                cx = cur[0] - wr * math.cos(math.radians(st))
                cy = cur[1] - hr * math.sin(math.radians(st))
                en = math.radians(st + sw)
                ex, ey = cx + wr * math.cos(en), cy + hr * math.sin(en)
                out.append('A%s %s 0 %d %d %s %s' % (fmt(wr), fmt(hr), 1 if abs(sw) > 180 else 0, 1 if sw > 0 else 0, fmt(ex), fmt(ey)))
                cur = (ex, ey)
            elif tag == 'close':
                out.append('Z')
                closed = True
    return ' '.join(out), closed


# ---------------------------------------------------------------- converter
class SlideConverter:
    def __init__(self, pkg, part, asset_dir, asset_prefix, comp_name):
        self.pkg = pkg
        self.part = part
        self.rels = pkg.rels(part)
        self.sld = pkg.xml(part)
        lay_part = [t for k, (ty, t) in self.rels.items() if ty == 'slideLayout'][0]
        self.layout = pkg.xml(lay_part)
        mas_part = [t for k, (ty, t) in pkg.rels(lay_part).items() if ty == 'slideMaster'][0]
        self.master = pkg.xml(mas_part)
        th_part = [t for k, (ty, t) in pkg.rels(mas_part).items() if ty == 'theme'][0]
        cm = self.master.find(q('p:clrMap')).attrib
        ovr = self.sld.find(q('p:clrMapOvr'))
        if ovr is not None and ovr.find(q('a:overrideClrMapping')) is not None:
            cm = ovr.find(q('a:overrideClrMapping')).attrib
        self.theme = Theme(pkg.xml(th_part), dict(cm))
        self.asset_dir = asset_dir
        self.asset_prefix = asset_prefix
        self.comp_name = comp_name
        self.images = {}       # media path -> js identifier
        self.defs = {}         # key -> svg def
        self.uses_math = False
        self.title = None
        self.notes = []
        self.bbox = [1e9, 1e9, -1e9, -1e9]
        self.anim = self.parse_timing()
        pres = pkg.xml('ppt/presentation.xml')
        self.default_text = pres.find(q('p:defaultTextStyle'))

    # ---------------- animations
    def parse_timing(self):
        """spid -> ('in'|'out', click index)."""
        out = {}
        timing = self.sld.find(q('p:timing'))
        if timing is None:
            return out
        main = None
        for ctn in timing.iter(q('p:cTn')):
            if ctn.get('nodeType') == 'mainSeq':
                main = ctn
                break
        if main is None:
            return out
        click = 0
        for par in main.find(q('p:childTnLst')):
            click += 1
            for ctn in par.iter(q('p:cTn')):
                cls = ctn.get('presetClass')
                if cls not in ('entr', 'exit'):
                    continue
                for tgt in ctn.iter(q('p:spTgt')):
                    spid = tgt.get('spid')
                    if spid not in out:
                        out[spid] = ('in' if cls == 'entr' else 'out', click)
                    elif cls == 'exit':
                        out[spid] = ('inout', out[spid][1], click)
        return out

    # ---------------- placeholders
    def find_ph(self, tree, ph):
        if ph is None:
            return None
        typ = ph.get('type', 'body')
        idx = ph.get('idx')
        cands = []
        for sp in tree.iter(q('p:sp')):
            p2 = sp.find('.//' + q('p:ph'))
            if p2 is None:
                continue
            t2 = p2.get('type', 'body')
            if idx is not None and p2.get('idx') == idx:
                return sp
            if t2 == typ or (typ in ('obj', 'body') and t2 in ('obj', 'body')):
                cands.append(sp)
        return cands[0] if cands else None

    def ph_chain(self, sp):
        """Layout and master shapes the placeholder inherits from."""
        ph = sp.find('.//' + q('p:ph'))
        if ph is None:
            return []
        lay = self.find_ph(self.layout, ph)
        typ = ph.get('type', 'body')
        mph = ET.Element('x', {'type': typ if typ in ('title', 'ctrTitle', 'body', 'subTitle', 'dt', 'ftr', 'sldNum') else 'body'})
        if typ in ('ctrTitle',):
            mph.set('type', 'title')
        mas = self.find_ph(self.master, mph)
        return [s for s in (mas, lay) if s is not None]

    # ---------------- transforms
    def frame(self, xfrm, groups):
        """Absolute (cx, cy, w, h, rot, flipH, flipV) of a shape."""
        off = xfrm.find(q('a:off'))
        ext = xfrm.find(q('a:ext'))
        x, y = float(off.get('x')), float(off.get('y'))
        w, h = float(ext.get('cx')), float(ext.get('cy'))
        rot = float(xfrm.get('rot', 0)) / 60000.0
        fh = xfrm.get('flipH') == '1'
        fv = xfrm.get('flipV') == '1'
        cx, cy = x + w / 2, y + h / 2
        for g in reversed(groups):
            gx, gy, gw, gh, cox, coy, cw, ch, grot, gfh, gfv = g
            sx = gw / cw if cw else 1
            sy = gh / ch if ch else 1
            cx = gx + (cx - cox) * sx
            cy = gy + (cy - coy) * sy
            # scale the extents along the shape's own axes
            r = math.radians(rot)
            ca, sa = abs(math.cos(r)), abs(math.sin(r))
            if sa > 0.7:
                w, h = w * sy, h * sx
            else:
                w, h = w * sx, h * sy
            gcx, gcy = gx + gw / 2, gy + gh / 2
            if gfh:
                cx = 2 * gcx - cx
                rot = -rot
                fh = not fh
            if gfv:
                cy = 2 * gcy - cy
                rot = -rot
                fv = not fv
            if grot:
                t = math.radians(grot)
                dx, dy = cx - gcx, cy - gcy
                cx = gcx + dx * math.cos(t) - dy * math.sin(t)
                cy = gcy + dx * math.sin(t) + dy * math.cos(t)
                rot += grot
        return px(cx), px(cy), px(w), px(h), rot % 360, fh, fv

    def grow_bbox(self, cx, cy, w, h, rot, pad=0):
        r = math.radians(rot)
        hw = (abs(w * math.cos(r)) + abs(h * math.sin(r))) / 2 + pad
        hh = (abs(w * math.sin(r)) + abs(h * math.cos(r))) / 2 + pad
        b = self.bbox
        b[0] = min(b[0], cx - hw)
        b[1] = min(b[1], cy - hh)
        b[2] = max(b[2], cx + hw)
        b[3] = max(b[3], cy + hh)

    # ---------------- fills/lines
    def style_color(self, sp, ref):
        st = sp.find(q('p:style'))
        if st is None:
            return None, 0
        r = st.find(q('a:' + ref))
        if r is None:
            return None, 0
        idx = int(r.get('idx', 0))
        c = self.theme.color(r[0]) if len(r) else None
        return c, idx

    def fill(self, sppr, sp, chain=()):
        for src in [sppr] + [s.find(q('p:spPr')) for s in reversed(chain)]:
            if src is None:
                continue
            for c in src:
                tag = c.tag.split('}')[1]
                if tag == 'noFill':
                    return None
                if tag == 'solidFill':
                    return self.theme.color_of(c)
                if tag == 'gradFill':
                    gs = c.find(q('a:gsLst'))
                    return ('grad', c)
                if tag == 'grpFill':
                    return getattr(self, '_grpfill', None)
        c, idx = self.style_color(sp, 'fillRef') if sp is not None else (None, 0)
        if c is None or idx == 0:
            return None
        style = self.theme.fills[min(idx, len(self.theme.fills)) - 1]
        if style.tag == q('a:solidFill'):
            return self.theme.color_of(style, c)
        if style.tag == q('a:gradFill'):
            return ('grad', style, c)
        return c

    def paint(self, f):
        """Fill descriptor -> (svg paint, opacity)."""
        if f is None:
            return 'none', 1
        if f[0] == 'grad':
            el = f[1]
            phc = f[2] if len(f) > 2 else None
            stops = []
            for gs in el.find(q('a:gsLst')):
                c = self.theme.color(gs[0], phc)
                if c:
                    stops.append((float(gs.get('pos')) / 1000.0, c))
            lin = el.find(q('a:lin'))
            ang = float(lin.get('ang', 0)) / 60000.0 if lin is not None else 90
            key = 'g' + str(abs(hash((tuple(stops), ang))) % 10 ** 8)
            if key not in self.defs:
                x2, y2 = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                st = ''.join('<stop offset="%s%%" stop-color="#%s"%s/>' % (fmt(p), c[0].lower(), ' stop-opacity="%s"' % fmt(c[1]) if c[1] < 1 else '') for p, c in stops)
                self.defs[key] = '<linearGradient id="%s-%s" x1="%s" y1="%s" x2="%s" y2="%s">%s</linearGradient>' % (
                    self.comp_name, key, fmt(0.5 - x2 / 2), fmt(0.5 - y2 / 2), fmt(0.5 + x2 / 2), fmt(0.5 + y2 / 2), st)
            return 'url(#%s-%s)' % (self.comp_name, key), 1
        return css_color(f)

    def line(self, sppr, sp, chain=()):
        """-> dict(width, color, dash, head, tail) or None."""
        ln = None
        for src in [sppr] + [s.find(q('p:spPr')) for s in reversed(chain)]:
            if src is not None and src.find(q('a:ln')) is not None:
                ln = src.find(q('a:ln'))
                break
        sc, idx = self.style_color(sp, 'lnRef') if sp is not None else (None, 0)
        width = None
        color = None
        if idx and sc is not None:
            base = self.theme.lines[min(idx, len(self.theme.lines)) - 1]
            width = float(base.get('w', 12700))
            color = self.theme.color_of(base.find(q('a:solidFill')), sc) if base.find(q('a:solidFill')) is not None else sc
        dash = None
        head = tail = None
        cap = None
        if ln is not None:
            if ln.find(q('a:noFill')) is not None:
                return None
            if ln.get('w'):
                width = float(ln.get('w'))
            sf = ln.find(q('a:solidFill'))
            if sf is not None:
                color = self.theme.color_of(sf)
            pd = ln.find(q('a:prstDash'))
            if pd is not None and pd.get('val') != 'solid':
                dash = pd.get('val')
            he, te = ln.find(q('a:headEnd')), ln.find(q('a:tailEnd'))
            if he is not None and he.get('type', 'none') != 'none':
                head = (he.get('type'), he.get('w', 'med'), he.get('len', 'med'))
            if te is not None and te.get('type', 'none') != 'none':
                tail = (te.get('type'), te.get('w', 'med'), te.get('len', 'med'))
            cap = ln.get('cap')
        if color is None:
            return None
        if width is None:
            width = 9525
        return dict(width=max(px(width), 0.5), color=color, dash=dash, head=head, tail=tail, cap=cap)

    def marker(self, end, color, which):
        typ, w, l = end
        sw = {'sm': 2, 'med': 3, 'lg': 5}
        mw, ml = sw.get(w, 3), sw.get(l, 3)
        hexc = color[0].lower()
        key = 'm-%s-%s-%s-%s-%s' % (typ, mw, ml, hexc, which)
        if key not in self.defs:
            if typ in ('triangle', 'stealth'):
                shape = '<path d="M0 0 L%s %s L0 %s Z" fill="#%s"/>' % (fmt(ml), fmt(mw / 2), fmt(mw), hexc)
            elif typ == 'arrow':
                shape = '<path d="M0 0 L%s %s L0 %s" fill="none" stroke="#%s" stroke-width="0.6"/>' % (fmt(ml), fmt(mw / 2), fmt(mw), hexc)
            elif typ == 'oval':
                shape = '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#%s"/>' % (fmt(ml / 2), fmt(mw / 2), fmt(ml / 2), fmt(mw / 2), hexc)
            else:
                shape = '<path d="M0 0 L%s %s L0 %s Z" fill="#%s"/>' % (fmt(ml), fmt(mw / 2), fmt(mw), hexc)
            refx = ml * (0.75 if typ in ('triangle', 'stealth', 'arrow') else 0.5)
            orient = 'auto-start-reverse' if which == 'head' else 'auto'
            self.defs[key] = ('<marker id="%s-%s" viewBox="0 0 %s %s" refX="%s" refY="%s" markerWidth="%s" markerHeight="%s" '
                              'markerUnits="strokeWidth" orient="%s" overflow="visible">%s</marker>') % (
                self.comp_name, key, fmt(ml), fmt(mw), fmt(refx), fmt(mw / 2), fmt(ml), fmt(mw), orient, shape)
        return 'url(#%s-%s)' % (self.comp_name, key)

    def shadow(self, sppr, sp):
        eff = None
        if sppr is not None and sppr.find(q('a:effectLst')) is not None:
            eff = sppr.find(q('a:effectLst'))
        else:
            st = sp.find(q('p:style')) if sp is not None else None
            if st is not None and st.find(q('a:effectRef')) is not None:
                idx = int(st.find(q('a:effectRef')).get('idx', 0))
                if idx:
                    eff = self.theme.effects[min(idx, len(self.theme.effects)) - 1].find(q('a:effectLst'))
        if eff is None:
            return None
        sh = eff.find(q('a:outerShdw'))
        if sh is None:
            return None
        c = self.theme.color(sh[0]) if len(sh) else ('000000', 0.4)
        blur = px(sh.get('blurRad', 0))
        dist = px(sh.get('dist', 0))
        d = math.radians(float(sh.get('dir', 0)) / 60000.0)
        dx, dy = dist * math.cos(d), dist * math.sin(d)
        key = 'sh-%s-%s-%s-%s-%s' % (fmt(dx), fmt(dy), fmt(blur), c[0], fmt(c[1]))
        key = re.sub(r'[^\w-]', '_', key)
        if key not in self.defs:
            self.defs[key] = ('<filter id="%s-%s" x="-20%%" y="-20%%" width="140%%" height="140%%">'
                              '<feDropShadow dx="%s" dy="%s" stdDeviation="%s" flood-color="#%s" flood-opacity="%s"/></filter>') % (
                self.comp_name, key, fmt(dx), fmt(dy), fmt(blur / 2), c[0].lower(), fmt(c[1]))
        return 'url(#%s-%s)' % (self.comp_name, key)

    # ---------------- images
    def image_ref(self, rid):
        typ, target = self.rels[rid]
        src = self.pkg.path(target)
        base = os.path.basename(src)
        if base.lower().endswith(('.emf', '.wmf')):
            print('  ! vector metafile not converted:', base, file=sys.stderr)
        if src not in self.images:
            ident = 'img_' + re.sub(r'\W', '_', os.path.splitext(base)[0])
            os.makedirs(self.asset_dir, exist_ok=True)
            shutil.copyfile(src, os.path.join(self.asset_dir, base))
            self.images[src] = (ident, base)
        return self.images[src][0], src

    # ---------------- text
    def text_levels(self, sp, chain, kind):
        """Return list of Lvl for levels 0..8 for this shape."""
        lv = [Lvl() for _ in range(9)]
        sources = [lst_levels(self.default_text)]
        tx = self.master.find(q('p:txStyles'))
        if kind == 'title':
            sources.append(lst_levels(tx.find(q('p:titleStyle'))))
        elif kind == 'body':
            sources.append(lst_levels(tx.find(q('p:bodyStyle'))))
        else:
            # text boxes and shapes use presentation defaults (otherStyle only for master shapes)
            pass
        for s in chain:
            tb = s.find(q('p:txBody'))
            if tb is not None:
                sources.append(lst_levels(tb.find(q('a:lstStyle'))))
        tb = sp.find(q('p:txBody'))
        if tb is not None:
            sources.append(lst_levels(tb.find(q('a:lstStyle'))))
        for src in sources:
            for i in range(9):
                if 'def' in src:
                    lv[i].merge(src['def'])
                lv[i].merge(src.get(i))
        return lv

    def run_style(self, lvl, rpr, font_color, scale):
        r = Lvl()
        r.rattrs = dict(lvl.rattrs)
        r.rchildren = dict(lvl.rchildren)
        if rpr is not None:
            r.merge_r(rpr)
        a = r.rattrs
        sz = float(a.get('sz', 1800)) / 100.0 * scale
        color = None
        if 'solidFill' in r.rchildren:
            color = self.theme.color_of(r.rchildren['solidFill'])
        if color is None:
            color = font_color or self.theme.color(ET.fromstring('<a:schemeClr xmlns:a="%s" val="tx1"/>' % NS['a']))
        latin = r.rchildren.get('latin')
        face = latin.get('typeface') if latin is not None else ''
        return dict(size=sz * 96 / 72.0, bold=a.get('b') == '1', italic=a.get('i') == '1',
                    u=a.get('u', 'none') != 'none', baseline=int(a.get('baseline', 0)),
                    color=color, caps=a.get('cap') == 'all', mono=face in ('Menlo', 'Courier New', 'Consolas', 'Monaco'),
                    strike=a.get('strike', 'noStrike') != 'noStrike')

    def text_body(self, sp, chain, cx, cy, w, h, rot, kind, font_color, fv=False):
        tb = sp.find(q('p:txBody'))
        if tb is None:
            return ''
        paras = tb.findall(q('a:p'))
        if not any(''.join(t.text or '' for t in p.iter(q('a:t'))).strip() or p.find('.//' + q('a14:m')) is not None for p in paras):
            return ''
        bp = {}
        for s in chain:
            t2 = s.find(q('p:txBody'))
            if t2 is not None and t2.find(q('a:bodyPr')) is not None:
                bp.update(t2.find(q('a:bodyPr')).attrib)
        bpel = tb.find(q('a:bodyPr'))
        bp.update(bpel.attrib)
        scale = 1.0
        spc_red = 0.0
        na = bpel.find(q('a:normAutofit'))
        if na is not None:
            scale = float(na.get('fontScale', 100000)) / 100000.0
            spc_red = float(na.get('lnSpcReduction', 0)) / 100000.0
        lI = px(bp.get('lIns', 91440))
        tI = px(bp.get('tIns', 45720))
        rI = px(bp.get('rIns', 91440))
        bI = px(bp.get('bIns', 45720))
        anchor = bp.get('anchor', 't')
        wrap = bp.get('wrap', 'square') != 'none'
        vert = bp.get('vert', 'horz')
        trot = float(bp.get('rot', 0)) / 60000.0
        bw, bh = w, h
        extra_rot = 0
        if vert in ('vert', 'eaVert'):
            extra_rot = 90
            bw, bh = h, w
        elif vert == 'vert270':
            extra_rot = -90
            bw, bh = h, w
        levels = self.text_levels(sp, chain, kind)
        has_math = tb.find('.//' + q('a14:m')) is not None
        # PowerPoint never mirrors text: a vertical flip turns it by 180 degrees
        total_rot = (rot + extra_rot + trot + (180 if fv else 0)) % 360
        if has_math:
            return self.math_text(tb, levels, cx, cy, bw, bh, total_rot, lI, tI, rI, bI, anchor, font_color, scale, wrap)

        avail = bw - lI - rI
        lines = []  # each: dict(items=[(text, style)], width, size, x0, align, bullet)
        auto_num = {}
        y = 0.0
        layout = []
        first = True
        for p in paras:
            ppr = p.find(q('a:pPr'))
            lvl_i = int(ppr.get('lvl', 0)) if ppr is not None else 0
            lvl = levels[lvl_i].copy()
            lvl.merge(ppr)
            a = lvl.attrs
            align = a.get('algn', 'l')
            marL = px(a.get('marL', 0))
            indent = px(a.get('indent', 0))
            # runs -> words
            tokens = []
            end_rpr = p.find(q('a:endParaRPr'))
            for c in p:
                tag = c.tag.split('}')[1]
                if tag in ('r', 'fld'):
                    st = self.run_style(lvl, c.find(q('a:rPr')), font_color, scale)
                    t = c.find(q('a:t'))
                    s = (t.text or '') if t is not None else ''
                    if st['caps']:
                        s = s.upper()
                    tokens.append((s, st))
                elif tag == 'br':
                    tokens.append(('\n', self.run_style(lvl, c.find(q('a:rPr')), font_color, scale)))
            endst = self.run_style(lvl, end_rpr, font_color, scale)
            # bullet
            bullet = None
            if tokens and any(t[0].strip() for t in tokens):
                ch = lvl.children
                if 'buChar' in ch:
                    char = ch['buChar'].get('char', '•')
                    bfont = ch.get('buFont')
                    if bfont is not None and bfont.get('typeface', '').startswith('Wingdings'):
                        char = {'§': '■', 'Ø': '➢', 'ü': '✓', 'q': '❑', 'v': '❖', 'n': '■', 'l': '●'}.get(char, '■')
                    bst = dict(tokens[0][1])
                    bst['bold'] = False
                    bst['italic'] = False
                    bst['u'] = False
                    if 'buSzPct' in ch:
                        bst['size'] *= float(ch['buSzPct'].get('val')) / 100000.0
                    if 'buClr' in ch:
                        bst['color'] = self.theme.color_of(ch['buClr'])
                    bullet = (char, bst)
                elif 'buAutoNum' in ch:
                    key = lvl_i
                    auto_num[key] = auto_num.get(key, int(ch['buAutoNum'].get('startAt', 1)) - 1) + 1
                    typ = ch['buAutoNum'].get('type', 'arabicPeriod')
                    n = auto_num[key]
                    txt = {'arabicPeriod': '%d.', 'arabicParenR': '%d)', 'arabicPlain': '%d'}.get(typ, '%d.') % n
                    if typ.startswith('alphaLc'):
                        txt = chr(96 + n) + ('.' if 'Period' in typ else ')')
                    bullet = (txt, dict(tokens[0][1]))
            # line spacing
            maxsz = max([t[1]['size'] for t in tokens if t[0]] or [endst['size']])
            ln = lvl.children.get('lnSpc')
            def spacing(el, base):
                if el is None or len(el) == 0:
                    return None
                c = el[0]
                if c.tag == q('a:spcPct'):
                    return ('pct', float(c.get('val')) / 100000.0)
                return ('pts', float(c.get('val')) / 100.0 * 96 / 72.0)
            lnsp = spacing(ln, maxsz)
            sb = spacing(lvl.children.get('spcBef'), maxsz)
            sa = spacing(lvl.children.get('spcAft'), maxsz)
            def sp_px(s, size):
                if s is None:
                    return 0
                return s[1] * size * 1.2 if s[0] == 'pct' else s[1]
            # wrap
            words = []
            for s, st in tokens:
                if s == '\n':
                    words.append(('\n', st))
                    continue
                for part in re.findall(r'\S+|\s+', s):
                    words.append((part, st))
            plines = [[]]
            cur_w = 0.0
            first_line_x = marL + indent if bullet is None else marL
            limit = avail - marL
            for word, st in words:
                if word == '\n':
                    plines.append([])
                    cur_w = 0.0
                    continue
                ww = text_width(word, st['size'] * (0.66 if st['baseline'] else 1), st['bold'], st['italic'], st['mono'])
                if wrap and plines[-1] and not word.isspace() and cur_w + ww > limit + 0.5:
                    # move trailing word chunk (attached to previous without space) is ignored
                    plines.append([])
                    cur_w = 0.0
                if not plines[-1] and word.isspace() and len(plines) > 1:
                    continue
                plines[-1].append((word, st))
                cur_w += ww
            if sb and not first:
                y += sp_px(sb, maxsz)
            first = False
            for li, items in enumerate(plines):
                while items and items[-1][0].isspace():
                    items = items[:-1]
                sizes = [st['size'] for t, st in items if t] or [endst['size']]
                lsz = max(sizes)
                if lnsp is None:
                    lh = lsz * 1.2 * (1 - spc_red)
                elif lnsp[0] == 'pct':
                    lh = lsz * 1.2 * max(lnsp[1] - spc_red, 0.5)
                else:
                    lh = lnsp[1]
                width = sum(text_width(t, st['size'] * (0.66 if st['baseline'] else 1), st['bold'], st['italic'], st['mono']) for t, st in items)
                layout.append(dict(items=items, y=y, lh=lh, size=lsz, align=align,
                                   x0=(marL + indent) if li == 0 and bullet is None else marL, width=width,
                                   bullet=bullet if li == 0 else None, bx=marL + indent))
                y += lh
            if sa:
                y += sp_px(sa, maxsz)
        total = y
        if anchor == 'ctr':
            top = tI + (bh - tI - bI - total) / 2
        elif anchor == 'b':
            top = bh - bI - total
        else:
            top = tI
        out = []
        for L in layout:
            if not L['items'] and not L['bullet']:
                continue
            base = top + L['y'] + (L['lh'] - L['size'] * (ASC + DESC)) / 2 + L['size'] * ASC
            if L['align'] == 'ctr':
                x, anchor_s = L['x0'] + lI + (avail - L['x0']) / 2, 'middle'
            elif L['align'] == 'r':
                x, anchor_s = bw - rI, 'end'
            else:
                x, anchor_s = lI + L['x0'], 'start'
            if not wrap and L['align'] == 'l':
                x = lI + L['x0']
            spans = []
            prev = None
            for t, st in L['items']:
                attrs = []
                fill, op = css_color(st['color'])
                attrs.append('fill="%s"' % fill)
                if op < 1:
                    attrs.append('fill-opacity="%s"' % fmt(op))
                fs = st['size'] * (0.66 if st['baseline'] else 1)
                attrs.append('font-size="%s"' % fmt(fs))
                if st['bold']:
                    attrs.append('font-weight="700"')
                if st['italic']:
                    attrs.append('font-style="italic"')
                if st['u']:
                    attrs.append('text-decoration="underline"')
                if st['mono']:
                    attrs.append('font-family="Menlo, monospace"')
                if st['baseline']:
                    attrs.append('baseline-shift="%s"' % ('super' if st['baseline'] > 0 else 'sub'))
                spans.append('<tspan %s>%s</tspan>' % (' '.join(attrs), html.escape(t).replace(' ', '&#160;')))
            bullet_svg = ''
            if L['bullet']:
                bch, bst = L['bullet']
                fill, op = css_color(bst['color'])
                bullet_svg = '<text x="%s" y="%s" font-size="%s" fill="%s">%s</text>' % (
                    fmt(lI + L['bx']), fmt(base), fmt(bst['size']), fill, html.escape(bch))
            out.append(bullet_svg + '<text x="%s" y="%s" text-anchor="%s" xml:space="preserve">%s</text>' % (
                fmt(x), fmt(base), anchor_s, ''.join(spans)))
        if not out:
            return ''
        tr = 'translate(%s %s)' % (fmt(cx), fmt(cy))
        if total_rot:
            tr += ' rotate(%s)' % fmt(total_rot)
        tr += ' translate(%s %s)' % (fmt(-bw / 2), fmt(-bh / 2))
        return '<g transform="%s">%s</g>' % (tr, ''.join(out))

    def math_text(self, tb, levels, cx, cy, bw, bh, rot, lI, tI, rI, bI, anchor, font_color, scale, wrap=True):
        """Text body containing OMML math -> foreignObject with KaTeX."""
        self.uses_math = True
        paras_html = []
        for p in tb.findall(q('a:p')):
            ppr = p.find(q('a:pPr'))
            lvl = levels[int(ppr.get('lvl', 0)) if ppr is not None else 0].copy()
            lvl.merge(ppr)
            align = {'l': 'left', 'ctr': 'center', 'r': 'right', 'just': 'justify'}.get(lvl.attrs.get('algn', 'l'), 'left')
            parts = []
            for c in p:
                tag = c.tag.split('}')[1]
                if tag == 'r':
                    st = self.run_style(lvl, c.find(q('a:rPr')), font_color, scale)
                    t = c.find(q('a:t'))
                    s = (t.text or '') if t is not None else ''
                    if not s:
                        continue
                    fill, op = css_color(st['color'])
                    style = 'font-size:%spx;color:%s;%s%s' % (fmt(st['size']), fill, 'font-weight:700;' if st['bold'] else '',
                                                             'font-style:italic;' if st['italic'] else '')
                    parts.append('<span style="%s">%s</span>' % (style, html.escape(s) if s.strip() else '&#160;' * len(s)))
                elif c.tag == q('a14:m'):
                    rpr = math_font(c)
                    st = self.run_style(lvl, rpr, font_color, scale)
                    tex = omml(c).strip()
                    tex = re.sub(r'\s+', ' ', tex)
                    fill, op = css_color(st['color'])
                    parts.append('<SvgMath tex="%s" :size="%s" color="%s"%s />' % (
                        html.escape(tex, quote=True), fmt(st['size']), fill, ' bold' if st['bold'] else ''))
                elif tag == 'br':
                    parts.append('<br />')
            if parts:
                paras_html.append('<div style="text-align:%s;line-height:1.2;white-space:%s">%s</div>' % (align, 'pre-wrap' if wrap else 'pre', ''.join(parts)))
        if not paras_html:
            return ''
        va = {'t': 'flex-start', 'ctr': 'center', 'b': 'flex-end'}.get(anchor, 'flex-start')
        tr = 'translate(%s %s)' % (fmt(cx), fmt(cy))
        if rot:
            tr += ' rotate(%s)' % fmt(rot)
        tr += ' translate(%s %s)' % (fmt(-bw / 2), fmt(-bh / 2))
        pad = 30  # math can be larger than its box; let it overflow
        return ('<g transform="%s"><foreignObject x="%s" y="%s" width="%s" height="%s" overflow="visible">'
                '<div xmlns="http://www.w3.org/1999/xhtml" style="width:100%%;height:100%%;box-sizing:border-box;padding:%spx %spx %spx %spx;'
                'display:flex;flex-direction:column;justify-content:%s">%s</div></foreignObject></g>') % (
            tr, fmt(-pad), fmt(-pad), fmt(bw + 2 * pad), fmt(bh + 2 * pad), fmt(tI + pad), fmt(rI + pad), fmt(bI + pad), fmt(lI + pad), va, ''.join(paras_html))

    # ---------------- shapes
    def wrap_anim(self, spid, svg):
        a = self.anim.get(spid)
        if not a or not svg:
            return svg
        if a[0] == 'in':
            return '<g v-click="%d">%s</g>' % (a[1], svg)
        if a[0] == 'out':
            return '<g v-click-hide="%d">%s</g>' % (a[1], svg)
        return '<g v-click="[%d, %d]">%s</g>' % (a[1], a[2], svg)

    def shape(self, sp, groups):
        nv = sp.find(q('p:nvSpPr'))
        if nv is None:
            nv = sp.find(q('p:nvCxnSpPr'))
        cnv = nv.find(q('p:cNvPr'))
        spid, name = cnv.get('id'), cnv.get('name', '')
        if cnv.get('hidden') == '1':
            return ''
        ph = nv.find('.//' + q('p:ph'))
        kind = None
        if ph is not None:
            t = ph.get('type', 'body')
            kind = 'title' if t in ('title', 'ctrTitle') else ('body' if t in ('body', 'obj', 'subTitle') else t)
            if kind in ('dt', 'ftr', 'sldNum'):
                return ''
        chain = self.ph_chain(sp) if ph is not None else []
        if kind == 'title':
            self.title = ' '.join(''.join(t.text or '' for t in p.iter(q('a:t'))) for p in sp.iter(q('a:p'))).strip()
            return ''
        sppr = sp.find(q('p:spPr'))
        xfrm = sppr.find(q('a:xfrm')) if sppr is not None else None
        if xfrm is None or xfrm.find(q('a:off')) is None:
            for s in reversed(chain):
                x2 = s.find(q('p:spPr')).find(q('a:xfrm'))
                if x2 is not None and x2.find(q('a:off')) is not None:
                    xfrm = x2
                    break
        if xfrm is None:
            return ''
        cx, cy, w, h, rot, fh, fv = self.frame(xfrm, groups)
        geom = sppr.find(q('a:prstGeom')) if sppr is not None else None
        cgeom = sppr.find(q('a:custGeom')) if sppr is not None else None
        prst = geom.get('prst') if geom is not None else ('rect' if cgeom is None else None)
        if cgeom is not None:
            d, closed = cust_path(cgeom, w, h)
        else:
            d, closed = preset_path(prst, w, h, adj_vals(geom))
        fill = self.fill(sppr, sp, chain) if closed else None
        ln = self.line(sppr, sp, chain)
        if sp.tag == q('p:cxnSp') and ln is None:
            ln = None
        parts = []
        if fill is not None or ln is not None:
            paint, op = self.paint(fill)
            attrs = ['d="%s"' % d, 'fill="%s"' % paint]
            if op < 1:
                attrs.append('fill-opacity="%s"' % fmt(op))
            if ln is not None:
                sc, sop = css_color(ln['color'])
                attrs.append('stroke="%s" stroke-width="%s"' % (sc, fmt(ln['width'])))
                if sop < 1:
                    attrs.append('stroke-opacity="%s"' % fmt(sop))
                if ln['dash']:
                    dl = {'dash': (4, 3), 'sysDash': (3, 1), 'sysDot': (1, 1), 'dot': (1, 3), 'lgDash': (8, 3), 'dashDot': (4, 3, 1, 3)}.get(ln['dash'], (4, 3))
                    attrs.append('stroke-dasharray="%s"' % ' '.join(fmt(v * ln['width']) for v in dl))
                if ln['cap'] == 'rnd':
                    attrs.append('stroke-linecap="round"')
                if ln['head']:
                    attrs.append('marker-start="%s"' % self.marker(ln['head'], ln['color'], 'head'))
                if ln['tail']:
                    attrs.append('marker-end="%s"' % self.marker(ln['tail'], ln['color'], 'tail'))
            tr = 'translate(%s %s)' % (fmt(cx), fmt(cy))
            if rot:
                tr += ' rotate(%s)' % fmt(rot)
            if fh or fv:
                tr += ' scale(%d %d)' % (-1 if fh else 1, -1 if fv else 1)
            tr += ' translate(%s %s)' % (fmt(-w / 2), fmt(-h / 2))
            parts.append('<path transform="%s" %s/>' % (tr, ' '.join(attrs)))
        # font color from style fontRef
        st = sp.find(q('p:style'))
        fcol = None
        if st is not None and st.find(q('a:fontRef')) is not None and len(st.find(q('a:fontRef'))):
            fcol = self.theme.color(st.find(q('a:fontRef'))[0])
        txt = self.text_body(sp, chain, cx, cy, w, h, rot, kind, fcol, fv)
        if txt:
            parts.append(txt)
        if not parts:
            return ''
        self.grow_bbox(cx, cy, w, h, rot, (ln['width'] if ln else 0))
        shadow = self.shadow(sppr, sp) if fill is not None or ln is not None else None
        body = ''.join(parts)
        attrs = ' data-name="%s"' % html.escape(name, quote=True)
        if shadow:
            attrs += ' filter="%s"' % shadow
        if len(parts) == 1 and not shadow:
            svg = parts[0].replace('<path ', '<path data-name="%s" ' % html.escape(name, quote=True), 1) if parts[0].startswith('<path') else '<g%s>%s</g>' % (attrs, body)
        else:
            svg = '<g%s>%s</g>' % (attrs, body)
        return self.wrap_anim(spid, svg)

    def picture(self, pic, groups):
        cnv = pic.find(q('p:nvPicPr')).find(q('p:cNvPr'))
        spid, name = cnv.get('id'), cnv.get('name', '')
        descr = re.sub(r'\s*AI-generated content may be incorrect\.', '', cnv.get('descr', ''))
        sppr = pic.find(q('p:spPr'))
        xfrm = sppr.find(q('a:xfrm'))
        if xfrm is None:
            return ''
        cx, cy, w, h, rot, fh, fv = self.frame(xfrm, groups)
        blip_fill = pic.find(q('p:blipFill'))
        blip = blip_fill.find(q('a:blip'))
        rid = blip.get(q('r:embed'))
        if not rid or rid not in self.rels:
            return ''
        if self.rels[rid][1].lower().endswith('.emf'):
            return self.emf_picture(pic, groups, rid)
        ident, src = self.image_ref(rid)
        try:
            iw, ih = Image.open(src).size
        except Exception:
            iw, ih = 100, 100
        sr = blip_fill.find(q('a:srcRect'))
        l = t = r = b = 0.0
        if sr is not None:
            l, t, r, b = [float(sr.get(k, 0)) / 100000.0 for k in ('l', 't', 'r', 'b')]
        opacity = 1
        am = blip.find(q('a:alphaModFix'))
        if am is not None:
            opacity = float(am.get('amt', 100000)) / 100000.0
        vx, vy = l * iw, t * ih
        vw, vh = iw * (1 - l - r), ih * (1 - t - b)
        geom = sppr.find(q('a:prstGeom'))
        prst = geom.get('prst') if geom is not None else 'rect'
        tr = 'translate(%s %s)' % (fmt(cx), fmt(cy))
        if rot:
            tr += ' rotate(%s)' % fmt(rot)
        if fh or fv:
            tr += ' scale(%d %d)' % (-1 if fh else 1, -1 if fv else 1)
        tr += ' translate(%s %s)' % (fmt(-w / 2), fmt(-h / 2))
        clip = ''
        if prst not in ('rect', None):
            d, _ = preset_path(prst, w, h, adj_vals(geom))
            key = 'clip-%s' % spid
            self.defs[key] = '<clipPath id="%s-%s"><path d="%s"/></clipPath>' % (self.comp_name, key, d)
            clip = ' clip-path="url(#%s-%s)"' % (self.comp_name, key)
        img = ('<svg width="%s" height="%s" viewBox="%s %s %s %s" preserveAspectRatio="none" overflow="hidden">'
               '<image :href="%s" width="%d" height="%d"%s/></svg>') % (
            fmt(w), fmt(h), fmt(vx), fmt(vy), fmt(vw), fmt(vh), ident, iw, ih, ' opacity="%s"' % fmt(opacity) if opacity < 1 else '')
        ln = self.line(sppr, None)
        outline = ''
        if ln is not None:
            sc, _ = css_color(ln['color'])
            outline = '<rect width="%s" height="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (fmt(w), fmt(h), sc, fmt(ln['width']))
        shadow = self.shadow(sppr, None)
        self.grow_bbox(cx, cy, w, h, rot)
        label = html.escape((name + (': ' + descr if descr else ''))[:200], quote=True)
        svg = '<g data-name="%s"%s><g transform="%s"%s>%s%s</g></g>' % (
            label, ' filter="%s"' % shadow if shadow else '', tr, clip, img, outline)
        return self.wrap_anim(spid, svg)

    def emf_picture(self, pic, groups, rid):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import emf2svg
        cnv = pic.find(q('p:nvPicPr')).find(q('p:cNvPr'))
        sppr = pic.find(q('p:spPr'))
        cx, cy, w, h, rot, fh, fv = self.frame(sppr.find(q('a:xfrm')), groups)
        vb, paths = emf2svg.conv(self.pkg.path(self.rels[rid][1]), None)
        tr = 'translate(%s %s)' % (fmt(cx - w / 2), fmt(cy - h / 2))
        self.grow_bbox(cx, cy, w, h, rot)
        svg = ('<g data-name="%s (vector drawing from EMF)" transform="%s"><svg width="%s" height="%s" viewBox="%s" '
               'preserveAspectRatio="none" overflow="visible">%s</svg></g>') % (
            html.escape(cnv.get('name', ''), quote=True), tr, fmt(w), fmt(h), ' '.join(fmt(v) for v in vb), paths)
        return self.wrap_anim(cnv.get('id'), svg)

    def walk(self, tree, groups):
        out = []
        for el in tree:
            tag = el.tag
            if tag == q('mc:AlternateContent'):
                choice = el.find(q('mc:Choice'))
                use = choice if choice is not None and choice.get('Requires') in ('a14', 'p14', 'a14 p14') else el.find(q('mc:Fallback'))
                if use is not None:
                    out.append(self.walk(use, groups))
            elif tag in (q('p:sp'), q('p:cxnSp')):
                out.append(self.shape(el, groups))
            elif tag == q('p:pic'):
                out.append(self.picture(el, groups))
            elif tag == q('p:grpSp'):
                gp = el.find(q('p:grpSpPr'))
                x = gp.find(q('a:xfrm'))
                cnv = el.find(q('p:nvGrpSpPr')).find(q('p:cNvPr'))
                if x is None:
                    g = groups
                else:
                    o, e = x.find(q('a:off')), x.find(q('a:ext'))
                    co, ce = x.find(q('a:chOff')), x.find(q('a:chExt'))
                    g = groups + [(float(o.get('x')), float(o.get('y')), float(e.get('cx')), float(e.get('cy')),
                                   float(co.get('x')), float(co.get('y')), float(ce.get('cx')), float(ce.get('cy')),
                                   float(x.get('rot', 0)) / 60000.0, x.get('flipH') == '1', x.get('flipV') == '1')]
                prev = getattr(self, '_grpfill', None)
                gf = gp.find(q('a:solidFill'))
                if gf is not None:
                    self._grpfill = self.theme.color_of(gf)
                inner = self.walk(el, g)
                self._grpfill = prev
                if inner:
                    out.append(self.wrap_anim(cnv.get('id'), '<g data-name="%s">%s</g>' % (html.escape(cnv.get('name', ''), quote=True), inner)))
            elif tag == q('p:graphicFrame'):
                print('  ! graphicFrame (table/chart) not converted', file=sys.stderr)
        return '\n'.join(o for o in out if o)

    def notes_text(self):
        for k, (ty, t) in self.rels.items():
            if ty == 'notesSlide':
                n = self.pkg.xml(t)
                paras = []
                for sp in n.iter(q('p:sp')):
                    ph = sp.find('.//' + q('p:ph'))
                    if ph is not None and ph.get('type') == 'body':
                        for p in sp.iter(q('a:p')):
                            s = ''.join(x.text or '' for x in p.iter(q('a:t'))).strip()
                            if s:
                                paras.append(s)
                return '\n'.join(paras)
        return ''

    def convert(self):
        tree = self.sld.find(q('p:cSld')).find(q('p:spTree'))
        body = self.walk(tree, [])
        b = self.bbox
        pad = 6
        if b[0] > b[2]:
            b = [0, 0, 1280, 720]
        vb = (max(b[0] - pad, 0), max(b[1] - pad, 0))
        vb = (vb[0], vb[1], min(b[2] + pad, 1280) - vb[0], min(b[3] + pad, 720) - vb[1])
        return body, vb


STYLE_ATTRS = ('fill', 'stroke', 'stroke-width', 'stroke-opacity', 'fill-opacity', 'fill-rule', 'font-size', 'font-weight',
               'font-style', 'font-family', 'text-decoration', 'stroke-dasharray', 'stroke-linecap', 'stroke-linejoin',
               'baseline-shift', 'text-anchor', 'opacity', 'stop-color', 'stop-opacity')
_attr_re = re.compile(r'\s(%s)="([^"]*)"' % '|'.join(re.escape(a) for a in sorted(STYLE_ATTRS, key=len, reverse=True)))

def styleize(svg):
    """Move presentation attributes into style="" (UnoCSS attributify would
    otherwise read e.g. font-size="24" as a utility class)."""
    def tag(m):
        name, attrs, close = m.group(1), m.group(2), m.group(3)
        found = _attr_re.findall(attrs)
        if not found:
            return m.group(0)
        rest = _attr_re.sub('', attrs)
        style = ';'.join('%s:%s' % (k, v + ('px' if k == 'font-size' and re.match(r'^[\d.]+$', v) else '')) for k, v in found)
        return '<%s style="%s"%s%s>' % (name, style, rest, close)
    return re.sub(r'<([a-zA-Z]+)(\s[^<>]*?)?(/?)>', tag, svg)


def emit_component(conv, body, vb, out_path, import_prefix, slide_no):
    imports = []
    for src, (ident, base) in sorted(conv.images.items(), key=lambda kv: kv[1][0]):
        imports.append("import %s from '%s/%s'" % (ident, import_prefix, base))
    if conv.uses_math:
        imports.append("import SvgMath from './SvgMath.vue'")
    defs = ''.join(conv.defs[k] for k in sorted(conv.defs))
    script = '<script setup>\n%s\n</script>\n\n' % '\n'.join(imports) if imports else ''
    svg = ('<template>\n<svg class="pptx-figure" viewBox="%s %s %s %s" xmlns="http://www.w3.org/2000/svg" '
           'role="img" aria-label="%s">\n%s%s\n</svg>\n</template>\n') % (
        fmt(vb[0]), fmt(vb[1]), fmt(vb[2]), fmt(vb[3]), html.escape(conv.title or '', quote=True),
        '<defs>%s</defs>\n' % styleize(defs) if defs else '', styleize(body))
    header = '<!-- Converted from %s, slide %d: "%s". Shapes are plain SVG; edit freely. -->\n' % (
        SOURCE_NAME, slide_no, (conv.title or '').replace('--', '-'))
    with open(out_path, 'w') as f:
        f.write(header + script + svg)


SOURCE_NAME = ''


def main():
    import argparse
    import tempfile
    import zipfile
    global SOURCE_NAME
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('pptx')
    ap.add_argument('--components', required=True, help='output directory for the .vue files')
    ap.add_argument('--assets', required=True, help='output directory for images')
    ap.add_argument('slides', nargs='+', help='SLIDE_NUMBER=ComponentName')
    args = ap.parse_args()
    SOURCE_NAME = os.path.basename(args.pptx)
    prefix = os.path.relpath(args.assets, args.components).replace(os.sep, '/')
    with tempfile.TemporaryDirectory() as root:
        zipfile.ZipFile(args.pptx).extractall(root)
        pkg = Package(root)
        parts = pkg.slide_parts()
        os.makedirs(args.components, exist_ok=True)
        meta = {}
        for item in args.slides:
            no, name = item.split('=')
            no = int(no)
            conv = SlideConverter(pkg, parts[no - 1], args.assets, prefix, name)
            print('slide', no, '->', name, file=sys.stderr)
            body, vb = conv.convert()
            emit_component(conv, body, vb, os.path.join(args.components, name + '.vue'), prefix, no)
            meta[no] = dict(name=name, title=conv.title, notes=conv.notes_text(),
                            clicks=max([a[-1] for a in conv.anim.values()] or [0]))
    print(json.dumps(meta, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
