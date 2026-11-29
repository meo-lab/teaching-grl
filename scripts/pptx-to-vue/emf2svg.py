#!/usr/bin/env python3
"""Minimal EMF -> SVG converter for path-based metafiles (pens, brushes,
moveTo/lineTo/polyBezier/polyline paths, fill/stroke)."""
import struct
import sys

def conv(src, dst):
    d = open(src, 'rb').read()
    i = 0
    objs = {}
    pen = {'color': '000000', 'width': 1, 'style': 0}
    brush = {'color': None}
    win_org = [0, 0]; win_ext = [1, 1]; vp_org = [0, 0]; vp_ext = [1, 1]
    frame = None; dev = None; mm = None
    path = []
    out = []
    cur = (0, 0)
    poly_fill = 'evenodd'

    def tx(x, y):
        return ((x - win_org[0]) * vp_ext[0] / win_ext[0] + vp_org[0],
                (y - win_org[1]) * vp_ext[1] / win_ext[1] + vp_org[1])

    def P(x, y):
        X, Y = tx(x, y)
        return '%.2f %.2f' % (X, Y)

    def colorref(v):
        return '%02x%02x%02x' % (v & 0xFF, (v >> 8) & 0xFF, (v >> 16) & 0xFF)

    def emit(fill, stroke):
        if not path:
            return
        dpath = ' '.join(path)
        f = '#' + brush['color'] if fill and brush['color'] else 'none'
        if stroke and pen['style'] != 5:
            sw = abs(pen['width'] * vp_ext[0] / win_ext[0]) or 1
            s = 'stroke="#%s" stroke-width="%.2f" stroke-linejoin="round" stroke-linecap="round"' % (pen['color'], sw)
        else:
            s = 'stroke="none"'
        out.append('<path d="%s" fill="%s" fill-rule="%s" %s/>' % (dpath, f, poly_fill, s))

    while i < len(d):
        t, size = struct.unpack('<II', d[i:i + 8])
        r = d[i + 8:i + size]
        if t == 1:  # header
            bounds = struct.unpack('<4i', r[0:16])
            frame = struct.unpack('<4i', r[16:32])
            dev = struct.unpack('<2i', r[64:72])
            mm = struct.unpack('<2i', r[72:80])
        elif t == 9:
            win_ext = list(struct.unpack('<2i', r[:8]))
        elif t == 10:
            win_org = list(struct.unpack('<2i', r[:8]))
        elif t == 11:
            vp_ext = list(struct.unpack('<2i', r[:8]))
        elif t == 12:
            vp_org = list(struct.unpack('<2i', r[:8]))
        elif t == 19:
            poly_fill = 'evenodd' if struct.unpack('<I', r[:4])[0] == 1 else 'nonzero'
        elif t == 38:  # CREATEPEN
            ih, style, wx, wy, col = struct.unpack('<IIiiI', r[:20])
            objs[ih] = ('pen', {'color': colorref(col), 'width': wx, 'style': style & 0xF})
        elif t == 95:  # EXTCREATEPEN
            ih, offBmi, cbBmi, offBits, cbBits, style, width, bstyle, col = struct.unpack('<IIIIIIIII', r[:36])
            objs[ih] = ('pen', {'color': colorref(col), 'width': width, 'style': style & 0xF})
        elif t == 39:  # CREATEBRUSHINDIRECT
            ih, bstyle, col, hatch = struct.unpack('<IIII', r[:16])
            objs[ih] = ('brush', {'color': None if bstyle == 1 else colorref(col)})
        elif t == 37:  # SELECTOBJECT
            ih = struct.unpack('<I', r[:4])[0]
            if ih & 0x80000000:
                stock = ih & 0x7FFFFFFF
                if stock == 5:  # NULL_BRUSH
                    brush = {'color': None}
                elif stock == 8:  # NULL_PEN
                    pen = dict(pen, style=5)
                elif stock in (0, 1, 2, 3, 4):
                    brush = {'color': ['ffffff', 'c0c0c0', '808080', '404040', '000000'][stock]}
                elif stock in (6, 7):
                    pen = {'color': 'ffffff' if stock == 6 else '000000', 'width': 1, 'style': 0}
            elif ih in objs:
                kind, val = objs[ih]
                if kind == 'pen':
                    pen = val
                else:
                    brush = val
        elif t == 40:  # DELETEOBJECT
            objs.pop(struct.unpack('<I', r[:4])[0], None)
        elif t == 59:  # BEGINPATH
            path = []
        elif t == 27:  # MOVETOEX
            x, y = struct.unpack('<2i', r[:8])
            path.append('M' + P(x, y))
            cur = (x, y)
        elif t == 54:  # LINETO
            x, y = struct.unpack('<2i', r[:8])
            path.append('L' + P(x, y))
        elif t in (88, 89, 86, 87, 85):  # POLYBEZIERTO16, POLYLINETO16, POLYGON16, POLYLINE16, POLYBEZIER16
            n = struct.unpack('<I', r[16:20])[0]
            pts = struct.unpack('<%dh' % (2 * n), r[20:20 + 4 * n])
            pts = [(pts[k], pts[k + 1]) for k in range(0, 2 * n, 2)]
            if t == 88:
                path.append('C' + ' '.join(P(*p) for p in pts))
            elif t == 89:
                path.append('L' + ' '.join(P(*p) for p in pts))
            elif t == 85:
                path.append('M' + P(*pts[0]) + ' C' + ' '.join(P(*p) for p in pts[1:]))
            else:
                path.append('M' + P(*pts[0]) + ' L' + ' '.join(P(*p) for p in pts[1:]) + (' Z' if t == 86 else ''))
                if t in (86, 87):
                    emit(t == 86, True)
                    path = []
        elif t == 61:  # CLOSEFIGURE
            path.append('Z')
        elif t == 62:  # FILLPATH
            emit(True, False); path = []
        elif t == 63:  # STROKEANDFILLPATH
            emit(True, True); path = []
        elif t == 64:  # STROKEPATH
            emit(False, True); path = []
        elif t == 14:
            break
        if size == 0:
            break
        i += size

    # rclFrame (0.01 mm) -> device pixels
    fx0 = frame[0] / 100.0 * dev[0] / mm[0]
    fy0 = frame[1] / 100.0 * dev[1] / mm[1]
    fx1 = frame[2] / 100.0 * dev[0] / mm[0]
    fy1 = frame[3] / 100.0 * dev[1] / mm[1]
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%.2f %.2f %.2f %.2f" preserveAspectRatio="none">\n%s\n</svg>\n' % (
        fx0, fy0, fx1 - fx0, fy1 - fy0, '\n'.join(out)))
    if dst:
        open(dst, 'w').write(svg)
    return (fx0, fy0, fx1 - fx0, fy1 - fy0), '\n'.join(out)

if __name__ == '__main__':
    conv(sys.argv[1], sys.argv[2])
