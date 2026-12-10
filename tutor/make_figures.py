#!/usr/bin/env python3
"""Draws the diagrams of the web tutor. Run: python3 make_figures.py

Each diagram goes to figures/NN-KEY.svg, where NN is the lecture and KEY is the
step ("2.4") or the worked example ("exA"). The server shows a diagram in the
step with that key. Colors come from the CSS classes of index.html (.fig ...).
"""
import math, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'figures')


def esc(t):
    return str(t).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


class Fig:
    def __init__(s, w, h):
        s.w, s.h, s.e = w, h, []

    def add(s, x):
        s.e.append(x)
        return s

    def rect(s, x, y, w, h, c='b', rx=4):
        return s.add('<rect class="%s" x="%g" y="%g" width="%g" height="%g" rx="%g"/>' % (c, x, y, w, h, rx))

    def circle(s, x, y, r, c='b'):
        return s.add('<circle class="%s" cx="%g" cy="%g" r="%g"/>' % (c, x, y, r))

    def ellipse(s, x, y, rx, ry, c='b'):
        return s.add('<ellipse class="%s" cx="%g" cy="%g" rx="%g" ry="%g"/>' % (c, x, y, rx, ry))

    def text(s, x, y, t, c=''):
        """Text centered at (x, y). Class 'tl' starts at x, 'tr' ends at x. A newline makes a new line."""
        lines = str(t).split('\n')
        for i, l in enumerate(lines):
            s.add('<text class="%s" x="%g" y="%g">%s</text>' % (c, x, y + (i - (len(lines) - 1) / 2) * 17, esc(l)))
        return s

    def box(s, x, y, w, h, t='', c='b', tc='', rx=4):
        s.rect(x, y, w, h, c, rx)
        return s.text(x + w / 2, y + h / 2, t, tc) if t != '' else s

    def line(s, x1, y1, x2, y2, c='l'):
        return s.add('<line class="%s" x1="%g" y1="%g" x2="%g" y2="%g"/>' % (c, x1, y1, x2, y2))

    def head(s, x, y, a, c='l'):
        k = {'l': 'hd', 'la': 'hda', 'lg': 'hdg', 'lx': 'hdx', 'lm': 'hdm'}[c.split()[0]]
        p = [(x, y)] + [(x - 10 * math.cos(a + d), y - 10 * math.sin(a + d)) for d in (0.38, -0.38)]
        return s.add('<polygon class="%s" points="%s"/>' % (k, ' '.join('%.1f,%.1f' % q for q in p)))

    def arrow(s, x1, y1, x2, y2, c='l', both=False):
        a = math.atan2(y2 - y1, x2 - x1)
        s.line(x1, y1, x2, y2, c).head(x2, y2, a, c)
        return s.head(x1, y1, a + math.pi, c) if both else s

    def curve(s, x1, y1, cx, cy, x2, y2, c='l'):
        """Quadratic curve with an arrow head at the end."""
        s.add('<path class="%s" d="M%g %g Q%g %g %g %g"/>' % (c, x1, y1, cx, cy, x2, y2))
        return s.head(x2, y2, math.atan2(y2 - cy, x2 - cx), c)

    def poly(s, pts, c='l'):
        return s.add('<polyline class="%s" points="%s"/>' % (c, ' '.join('%g,%g' % p for p in pts)))

    def brace(s, x1, x2, y, t, c='tm ts', up=False):
        """A bracket under (or over) the range x1..x2 with a label."""
        d = -6 if up else 6
        s.poly([(x1, y), (x1, y + d), (x2, y + d), (x2, y)], 'lm')
        return s.text((x1 + x2) / 2, y + d * 3.2, t, c)

    def save(s, name):
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, name + '.svg'), 'w', encoding='utf-8') as f:
            f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" role="img">\n%s\n</svg>\n'
                    % (s.w, s.h, s.w, '\n'.join(s.e)))


def bits(f, x, y, fields, h=36):
    """An address as a row of fields: [(label, width, class)]. Returns the x of each field border."""
    xs = [x]
    for label, w, c in fields:
        f.box(xs[-1], y, w, h, label, c, 'tb')
        xs.append(xs[-1] + w)
    return xs


# ---------- lecture 10: caches ----------

def l10():
    # 2.2 block and offset, with the numbers of the lesson example
    f = Fig(680, 250)
    f.text(340, 16, 'Block size 128 bytes = 2^7: the low 7 bits of the address are the block offset', 'tb')
    xs = bits(f, 110, 40, [('upper 25 bits: which block', 330, 'b'), ('offset (7 bits)', 130, 'h')])
    f.text(100, 58, 'address', 'tr tm')
    f.text(340, 92, '0x7fffa3f4  =  block start 0x7fffa380  +  offset 0x74', 'tc')
    f.text(60, 150, 'memory', 'tr tm')
    for i, (lab, c) in enumerate([('…', 'n'), ('block\n0x7fffa300', 'b'), ('block\n0x7fffa380', 'h'), ('block\n0x7fffa400', 'b'), ('…', 'n')]):
        f.box(70 + i * 116, 125, 116, 50, lab, c, 'tc' if lab != '…' else '')
    bx = 70 + 2 * 116
    px = bx + 116 * 0x74 / 128
    f.line(px, 125, px, 175, 'la')
    f.arrow(px, 205, px, 179, 'la')
    f.text(px, 218, 'byte 0x7fffa3f4 (offset 0x74 = 116)', 'ta ts')
    f.text(340, 240, 'On a miss the cache gets the full block, not only this byte.', 'tm ts')
    f.save('10-2.2')

    # 2.3 placement: one cache of 8 lines, three organizations
    f = Fig(680, 345)
    f.text(340, 16, 'One cache with 8 lines, organized in three ways. Where can block number 12 go?', 'tb')
    cols = [(60, 'Direct-mapped', '8 sets of 1 line', [[i] for i in range(8)], 12 % 8, '12 mod 8 = set 4:\none line only'),
            (270, '2-way set-associative', '4 sets of 2 lines', [[0, 1], [2, 3], [4, 5], [6, 7]], 12 % 4, '12 mod 4 = set 0:\none of 2 lines'),
            (480, 'Fully associative', '1 set of 8 lines', [list(range(8))], 0, 'no index:\nany of the 8 lines')]
    for x, name, sub, sets, hit, note in cols:
        f.text(x + 70, 44, name, 'tb')
        f.text(x + 70, 62, sub, 'tm ts')
        y = 80
        for si, lines in enumerate(sets):
            for ln in lines:
                f.box(x + 30, y, 80, 22, 'line %d' % ln, 'h' if si == hit else 'b', 'ts')
                y += 22
            f.poly([(x + 22, y - 22 * len(lines) + 2), (x + 16, y - 22 * len(lines) + 2), (x + 16, y - 2), (x + 22, y - 2)], 'lm')
            f.text(x + 10, y - 11 * len(lines), 'set %d' % si if len(sets) > 1 else 'set 0', 'tr tm ts')
            y += 4 if len(sets) > 1 else 0
        f.text(x + 70, 318, note, 'ta ts')
    f.save('10-2.3')

    # 2.4 the lookup
    f = Fig(680, 372)
    f.text(340, 16, 'A cache lookup (2-way set-associative, 4 sets)', 'tb')
    xs = bits(f, 150, 36, [('tag', 200, 'h'), ('index', 90, 'g'), ('offset', 90, 'y')])
    f.text(140, 54, 'address', 'tr tm')
    # the sets
    top = 130
    for way in range(2):
        x0 = 150 + way * 250
        f.text(x0 + 105, top - 14, 'way %d' % way, 'tm ts')
        for r in range(4):
            c = 'g' if r == 2 else 'b'
            f.box(x0, top + r * 30, 24, 30, 'V', c, 'ts')
            f.box(x0 + 24, top + r * 30, 76, 30, 'tag', c, 'ts')
            f.box(x0 + 100, top + r * 30, 110, 30, 'data (one block)', c, 'ts')
    for r in range(4):
        f.text(132, top + r * 30 + 15, 'set %d' % r, 'tr ts' + (' tg tb' if r == 2 else ' tm'))
    # 1: the index selects the set
    f.poly([(xs[1] + 45, 72), (xs[1] + 45, 96), (60, 96), (60, top + 75), (88, top + 75)], 'lg')
    f.head(92, top + 75, 0, 'lg')
    f.text(64, 84, '1  index selects the set', 'tl tg ts')
    # 2: compare the tags
    for way in range(2):
        cx = 150 + way * 250 + 36
        f.circle(cx, 286, 14, 'h')
        f.text(cx, 286, '=', 'tb')
        f.line(cx, top + 90, cx, 272, 'la')
    f.poly([(xs[0] + 100, 72), (xs[0] + 100, 104), (630, 104), (630, 286), (452, 286)], 'la d')
    f.line(422, 286, 202, 286, 'la d')
    f.text(624, 304, '2  compare the tag with each valid line of the set', 'tr ta ts')
    f.text(346, 334, '3  a valid line with an equal tag is a hit; the offset then selects the byte in its data', 'ts')
    f.text(346, 354, '4  no equal tag in the set is a miss: get the block from memory', 'tm ts')
    f.save('10-2.4')

    # 2.7 the three designs on a time axis
    f = Fig(680, 338)
    f.text(340, 16, 'Which address does the cache use? The path of a load that hits', 'tb')
    f.arrow(170, 310, 650, 310, 'lm')
    f.text(410, 322, 'time', 'tm ts')
    rows = [(50, 'PIPT', 'TLB, then cache:\nin series, slowest'),
            (140, 'VIVT', 'no TLB on a hit: fastest,\nbut flush and aliasing'),
            (230, 'VIPT', 'TLB and cache overlap')]
    for y, name, note in rows:
        f.text(20, y + 18, name, 'tl tb')
        f.text(20, y + 46, note, 'tl tm ts')
    f.box(180, 50, 130, 36, 'TLB: VPN → PPN', 'y')
    f.box(310, 50, 150, 36, 'read the set\n(physical index)', 'g', 'ts')
    f.box(460, 50, 110, 36, 'compare\nphysical tag', 'h', 'ts')
    f.box(180, 140, 150, 36, 'read the set\n(virtual index)', 'g', 'ts')
    f.box(330, 140, 110, 36, 'compare\nvirtual tag', 'h', 'ts')
    f.box(180, 222, 130, 30, 'TLB: VPN → PPN', 'y')
    f.box(180, 254, 150, 36, 'read the set\n(virtual index)', 'g', 'ts')
    f.box(330, 238, 110, 36, 'compare\nphysical tag', 'h', 'ts')
    for x, y in [(570, 68), (440, 158), (440, 256)]:
        f.line(x, y - 26, x, y + 26, 'la d')
        f.text(x + 8, y, 'data ready', 'tl ta ts')
    f.save('10-2.7')

    # 2.7 the aliasing limit
    f = Fig(680, 300)
    f.text(340, 16, 'VIPT without aliasing: the index must be inside the page offset (4 KB pages: 12 bits)', 'tb')
    f.text(100, 62, 'virtual\naddress', 'tr tm ts')
    bits(f, 110, 44, [('virtual page number: the TLB translates it', 330, 'y'), ('page offset (12 bits)', 220, 'b')])
    f.line(440, 36, 440, 250, 'lm d')
    f.text(100, 128, '32 KB, 8-way', 'tr tb ts')
    f.text(100, 146, '4 KB in each way', 'tr tm ts')
    bits(f, 110, 118, [('physical tag (from the TLB)', 330, 'h'), ('index + block offset = 12 bits', 220, 'g')])
    f.text(448, 172, 'OK: same index after translation', 'tl tg ts')
    f.text(100, 222, '32 KB, 2-way', 'tr tb ts')
    f.text(104, 240, '16 KB in each way', 'tr tm ts')
    bits(f, 110, 212, [('physical tag', 270, 'h'), ('index + block offset = 14 bits', 280, 'r')])
    f.text(450, 266, 'Not OK: 2 index bits come from the virtual page number.', 'tx ts')
    f.text(450, 284, 'Two virtual pages of one physical page can go to different sets (aliasing).', 'tx ts')
    f.save('10-2.7b')


# ---------- lecture 12: storage ----------

def l12():
    # 2.2 the structure of a disk (3 platters, as in the lesson example)
    f = Fig(680, 300)
    f.text(170, 16, 'Side view: a stack of 3 platters', 'tb')
    f.text(510, 16, 'Top view: one surface', 'tb')
    f.line(150, 40, 150, 250, 'l')                                  # spindle
    f.box(292, 50, 14, 200, '', 'b')                                # the arm block: all heads move together
    for i, y in enumerate((80, 140, 200)):
        f.rect(40, y, 220, 12, 'b', 2)
        for hy, d in ((y - 9, 1), (y + 21, -1)):                    # one head for each surface
            f.line(292, hy, 222, hy, 'la')
            f.add('<polygon class="hda" points="%g,%g %g,%g %g,%g"/>' % (214, hy + 7 * d, 222, hy - 3 * d, 206, hy - 3 * d))
    for x in (86, 214):                                             # one cylinder
        f.line(x, 62, x, 230, 'lg d')
    f.text(150, 266, 'cylinder: the same track on all 6 surfaces', 'tg ts')
    f.text(150, 284, 'surfaces = heads = 2 × platters = 6', 'tm ts')
    f.text(318, 74, 'heads:', 'tl ta ts')
    f.text(318, 90, 'one for each', 'tl ta ts')
    f.text(318, 106, 'surface, all', 'tl ta ts')
    f.text(318, 122, 'move together', 'tl ta ts')
    f.text(34, 68, 'platter', 'tl tm ts')
    cx, cy = 510, 150
    for r in (100, 82, 64, 46, 28):
        f.circle(cx, cy, r, 'n')
    for k in range(12):
        a = math.radians(30 * k)
        f.line(cx + 28 * math.cos(a), cy + 28 * math.sin(a), cx + 100 * math.cos(a), cy + 100 * math.sin(a), 'lm')
    f.add('<circle class="lg" cx="%g" cy="%g" r="73"/>' % (cx, cy))                                   # one track
    a1, a2 = math.radians(-60), math.radians(-30)
    seg = lambda r, a: '%.1f %.1f' % (cx + r * math.cos(a), cy + r * math.sin(a))
    f.add('<path class="h" d="M%s A82 82 0 0 1 %s L%s A64 64 0 0 0 %s Z"/>' % (seg(82, a1), seg(82, a2), seg(64, a2), seg(64, a1)))
    f.circle(cx, cy, 6, 'b')
    f.text(cx, 266, 'track: one circle (green)', 'tg ts')
    f.text(cx, 284, 'sector: one piece of a track (blue)', 'ta ts')
    f.save('12-2.2')

    # 2.3 the parts of the access time, with the numbers of the lesson example
    f = Fig(680, 270)
    f.text(340, 16, 'Disk access time, when controller time and queuing delay are zero', 'tb')
    parts = [(40, 190, 'seek', 'y', 'the head moves to\nthe correct cylinder', 'cylinders to cross ×\ntime for one cylinder'),
             (230, 250, 'rotational latency', 'h', 'the disk turns until the\nsector is under the head', '0 to 1 rotation.\nAverage = half a rotation'),
             (480, 160, 'data transfer', 'g', 'the sectors move\nunder the head', 'number of sectors ×\ntime for one sector')]
    for x, w, name, c, what, how in parts:
        f.box(x, 44, w, 40, name, c, 'tb')
        f.text(x + w / 2, 112, what, 'ts')
        f.text(x + w / 2, 160, how, 'tm ts')
    f.arrow(40, 196, 640, 196, 'lm')
    f.text(340, 208, 'time', 'tm ts')
    f.text(340, 234, 'Example: 7,500 RPM and 400 sectors per track.', 'ts')
    f.text(340, 252, 'Rotation = 8,000 µs. One sector = 20 µs. Average rotational latency = 4,000 µs.', 'ts')
    f.save('12-2.3')

    # 2.13 the small write of RAID 4
    f = Fig(680, 290)
    f.text(340, 16, 'RAID 4, a small write to D0: 2 reads and 2 writes, on 2 disks', 'tb')
    xs = [60, 180, 300, 420, 560]
    for x, name in zip(xs, ['D0', 'D1', 'D2', 'D3', 'P']):
        hot = name in ('D0', 'P')
        f.box(x, 40, 80, 54, name + ('\nparity disk' if name == 'P' else '\ndata disk'), 'h' if hot else 'b', 'ts' if not hot else 'ts tb')
    f.text(340, 110, 'D1, D2 and D3 are not accessed', 'tm ts')
    f.box(170, 190, 340, 44, 'new P = old P XOR old D0 XOR new D0', 'g', 'tc tb')
    f.arrow(80, 96, 200, 188, 'la')
    f.text(74, 150, '1  read\nold D0', 'tr ta ts')
    f.arrow(215, 188, 110, 96, 'lg')
    f.text(196, 132, '3  write new D0', 'tl tg ts')
    f.arrow(600, 96, 480, 188, 'la')
    f.text(606, 150, '2  read\nold P', 'tl ta ts')
    f.arrow(465, 188, 572, 96, 'lg')
    f.text(486, 132, '4  write new P', 'tr tg ts')
    f.text(340, 256, 'Each write uses the parity disk: two writes cannot go in parallel.', 'tx ts')
    f.text(340, 274, 'The parity disk is the bottleneck of RAID 4.', 'tx ts')
    f.save('12-2.13')

    # 2.14 RAID 4 and RAID 5: the layout of slide 21 and the two writes of the lesson example
    f = Fig(680, 330)
    f.text(340, 16, 'Write block 1 and block 6 at the same time', 'tb')
    def grid(x0, name, parity_col, note, c_note, bad):
        f.text(x0 + 150, 42, name, 'tb')
        blk = 0
        for d in range(5):
            f.text(x0 + d * 60 + 30, 62, 'Disk %d' % d, 'tm ts')
        for r in range(6):
            pc = parity_col(r)
            for d in range(5):
                if d == pc:
                    lab, c = 'P%d' % r, 'y'
                    if r in (0, 1):
                        c = 'r' if bad else 'g'
                else:
                    lab, c = str(blk), 'b'
                    if blk in (1, 6):
                        c = 'h'
                    blk += 1
                f.box(x0 + d * 60 + 4, 74 + r * 32, 52, 28, lab, c, 'tb' if c in 'hrg' else '')
        f.text(x0 + 150, 286, note, c_note + ' ts')
    grid(20, 'RAID 4: one parity disk', lambda r: 4,
         'Block 1 needs disks 1 and 4. Block 6 needs\ndisks 2 and 4. The writes wait at disk 4.', 'tx', True)
    grid(360, 'RAID 5: parity on all disks', lambda r: 4 - r % 5,
         'Block 1 needs disks 1 and 4. Block 6 needs\ndisks 2 and 3. The writes go in parallel.', 'tg', False)
    f.save('12-2.14')


# ---------- lecture 14: coherence ----------

def edge(f, a, b, c='l', off=0, r=34):
    """An arrow from the circle at a to the circle at b. off moves it sideways (for two arrows between two states)."""
    (x1, y1), (x2, y2) = a, b
    d = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    nx, ny = -uy * off, ux * off
    f.arrow(x1 + ux * r + nx, y1 + uy * r + ny, x2 - ux * (r + 2) + nx, y2 - uy * (r + 2) + ny, c)


def state(f, p, name, sub):
    f.circle(p[0], p[1], 34, 'b')
    f.text(p[0], p[1] - 6, name, 'tb')
    f.text(p[0], p[1] + 11, sub, 'tm ts')


def l14():
    # 2.6 the MSI state diagram (the transitions of the two tables of the step, without replacements)
    f = Fig(680, 366)
    f.text(340, 16, 'MSI: the state of one block in one cache', 'tb')
    I, S, M = (90, 270), (340, 70), (590, 270)
    state(f, I, 'I', 'invalid'), state(f, S, 'S', 'shared'), state(f, M, 'M', 'modified')
    edge(f, I, S, 'la', -7), edge(f, S, I, 'lx d', -7)
    edge(f, S, M, 'la', -7), edge(f, M, S, 'lx d', -7)
    edge(f, I, M, 'la', -7), edge(f, M, I, 'lx d', -7)
    f.text(196, 150, 'CPU read:\nread request', 'tr ta ts')
    f.text(222, 196, 'sees read-exclusive\nor upgrade request', 'tl tx ts')
    f.text(484, 150, 'CPU write:\nupgrade request', 'tl ta ts')
    f.text(386, 152, 'sees read request:\nwrite back', 'tr tx ts')
    f.text(340, 248, 'CPU write: read-exclusive request', 'ta ts')
    f.text(340, 294, 'sees read-exclusive request: write back', 'tx ts')
    f.line(90, 326, 130, 326, 'la'), f.text(138, 326, 'event from the processor of this cache, and the bus request that the cache sends', 'tl ts')
    f.line(90, 348, 130, 348, 'lx d'), f.text(138, 348, 'request that this cache sees on the bus from another cache, and its action', 'tl ts')
    f.save('14-2.6')

    # 2.10 MESI, processor side
    I, E, S, M = (110, 190), (340, 80), (340, 300), (570, 190)
    f = Fig(680, 390)
    f.text(340, 16, 'MESI, processor side: the processor of this cache accesses the block', 'tb')
    for p, n, sub in ((I, 'I', 'invalid'), (E, 'E', 'exclusive'), (S, 'S', 'shared'), (M, 'M', 'modified')):
        state(f, p, n, sub)
    edge(f, I, E, 'la'), edge(f, I, S, 'la'), edge(f, I, M, 'la'), edge(f, S, M, 'la'), edge(f, E, M, 'lg')
    f.text(206, 112, 'load miss, "Share" = 0:\nread request', 'tr ta ts')
    f.text(206, 268, 'load miss, "Share" = 1:\nread request', 'tr ta ts')
    f.text(340, 176, 'store miss: read-exclusive request', 'ta ts')
    f.text(474, 112, 'store hit:\nNO bus request (silent)', 'tl tg ts tb')
    f.text(474, 268, 'store hit:\nupgrade request', 'tl ta ts')
    f.text(340, 352, 'No change of state and no bus request: a load hit in M, E or S, and a store hit in M.', 'ts')
    f.text(340, 372, 'Blue: the cache sends a bus request (a bus broadcast). Green: no bus request.', 'tm ts')
    f.save('14-2.10')

    # 2.10 MESI, bus side
    f = Fig(680, 390)
    f.text(340, 16, 'MESI, bus side: this cache has the block and sees a request from another cache', 'tb')
    for p, n, sub in ((I, 'I', 'invalid'), (E, 'E', 'exclusive'), (S, 'S', 'shared'), (M, 'M', 'modified')):
        state(f, p, n, sub)
    edge(f, M, S, 'la'), edge(f, E, S, 'la'), edge(f, M, I, 'lx'), edge(f, E, I, 'lx'), edge(f, S, I, 'lx')
    f.text(474, 268, 'read request: supply the data,\nmemory gets it, pull "Share"', 'tl ta ts')
    f.text(350, 236, 'read request:\npull "Share"', 'tl ta ts')
    f.text(206, 112, 'read-exclusive\nrequest', 'tr tx ts')
    f.text(206, 268, 'read-exclusive or\nupgrade request', 'tr tx ts')
    f.text(354, 176, 'read-exclusive: supply the data', 'tl tx ts')
    f.text(340, 352, 'S sees a read request: pull "Share" and stay in S. I (or a different tag): no action.', 'ts')
    f.text(340, 372, 'Blue: another cache reads, so this cache goes to S. Red: another cache writes, so this cache goes to I.', 'tm ts')
    f.save('14-2.10b')


# ---------- lecture 15: synchronization ----------

def l15():
    # 2.3 the broken lock: the order [C1: L1] [C2: L1] [C1: L2] [C2: L2] of the lesson
    f = Fig(680, 270)
    f.text(340, 16, 'The broken lock: test (L1) and set (L2) are two steps', 'tb')
    f.text(60, 68, 'C1', 'tb'), f.text(60, 124, 'C2', 'tb'), f.text(60, 180, 'lk', 'tb tc')
    f.box(100, 48, 130, 40, 'L1: reads lk = 0', 'b', 'ts')
    f.box(240, 104, 130, 40, 'L1: reads lk = 0', 'r', 'ts')
    f.box(380, 48, 130, 40, 'L2: lk = 1', 'b', 'ts')
    f.box(520, 104, 130, 40, 'L2: lk = 1', 'b', 'ts')
    f.box(100, 164, 280, 32, '0', 'g', 'tc')
    f.box(380, 164, 270, 32, '1', 'y', 'tc')
    f.line(234, 74, 376, 74, 'lx d')
    f.text(305, 60, 'not atomic', 'tx ts')
    f.arrow(100, 216, 650, 216, 'lm')
    f.text(375, 228, 'time', 'tm ts')
    f.text(340, 252, 'The two cores read 0 before one of them writes 1. The two are in the critical section together.', 'tx ts')
    f.save('15-2.3')

    # 2.8 the simple barrier fails at its second use (the 7 steps of the table)
    f = Fig(680, 330)
    f.text(340, 16, 'The simple barrier, used two times: slow (C1) and fast (C2), total = 2', 'tb')
    ev = [(0, 'arrives\n(L1 to L5)', 'b'), (0, 'L9: reads 0,\nspins', 'b'), (1, 'arrives last:\nrelease = 1', 'g'), (1, 'Work', 'b'),
          (1, 'at barrier 2:\nrelease = 0', 'r'), (1, 'L9: spins', 'b'), (0, 'L9: reads 0\nagain', 'r')]
    cnt, rel = [1, 1, 0, 0, 1, 1, 1], [0, 0, 1, 1, 0, 0, 0]
    f.text(50, 82, 'C1 slow', 'tb ts'), f.text(50, 138, 'C2 fast', 'tb ts'), f.text(50, 190, 'count', 'tc'), f.text(50, 226, 'release', 'tc')
    for i, (lane, lab, c) in enumerate(ev):
        x = 92 + i * 84
        f.text(x + 40, 46, 'step %d' % (i + 1), 'tm ts')
        f.box(x, 60 + lane * 56, 80, 44, lab, c, 'ts')
        f.box(x, 176, 80, 28, cnt[i], 'b', 'tc')
        f.box(x, 212, 80, 28, rel[i], 'g' if rel[i] else 'b', 'tc tb' if rel[i] else 'tc')
    f.arrow(92, 258, 676, 258, 'lm')
    f.text(382, 270, 'time', 'tm ts')
    f.text(340, 294, 'The signal release = 1 exists only for a short time. The reset of the second barrier erases it.', 'tx ts')
    f.text(340, 312, 'After step 7 the two threads spin and cannot leave.', 'tx ts')
    f.save('15-2.8')

    # 2.13 sequential consistency: program order in each processor, one interleaved order for all
    f = Fig(680, 300)
    f.text(340, 16, 'Sequential consistency: keep the order of each processor, interleave the processors', 'tb')
    f.text(110, 48, 'Program order', 'tb ts')
    f.text(40, 84, 'P0', 'tb'), f.text(40, 132, 'P1', 'tb')
    f.box(64, 68, 46, 32, 'a1', 'h', 'tc'), f.arrow(110, 84, 130, 84), f.box(132, 68, 46, 32, 'a2', 'h', 'tc')
    f.box(64, 116, 46, 32, 'b1', 'g', 'tc'), f.arrow(110, 132, 130, 132), f.box(132, 116, 46, 32, 'b2', 'g', 'tc')
    f.text(110, 180, 'a1 is before a2.\nb1 is before b2.', 'tm ts')
    f.line(220, 40, 220, 280, 'lm d')
    f.text(450, 48, 'One interleaved order that all processors see', 'tb ts')
    rows = [('a1 a2 b1 b2', 'possible', 'tg'), ('a1 b1 a2 b2', 'possible', 'tg'), ('b1 a1 b2 a2', 'possible', 'tg'),
            ('a2 a1 b1 b2', 'not possible: a2 is before a1', 'tx')]
    for r, (seq, note, c) in enumerate(rows):
        y = 66 + r * 44 + (14 if r == 3 else 0)
        for k, op in enumerate(seq.split()):
            f.box(250 + k * 54, y, 46, 30, op, ('h' if op[0] == 'a' else 'g') if r < 3 or k > 1 else 'r', 'tc')
        f.text(480, y + 15, note, 'tl ts ' + c)
    f.text(450, 270, '6 orders are possible for 2 + 2 steps. A result is possible if one of them gives it.', 'tm ts')
    f.save('15-2.13')


# ---------- lecture 9: virtual memory ----------

def l09():
    # 2.4 translation of one address, with the slide example of the lesson
    f = Fig(680, 300)
    f.text(340, 16, 'Translation of one address (32-bit addresses, 4 KB pages)', 'tb')
    f.text(120, 60, 'virtual address\n0xFC51908B', 'tr ts')
    bits(f, 140, 42, [('VPN = 0xFC519', 280, 'h'), ('offset = 0x08B', 160, 'y')])
    f.text(120, 250, 'physical address\n0x0015208B', 'tr ts')
    bits(f, 140, 232, [('PPN = 0x00152', 280, 'g'), ('offset = 0x08B', 160, 'y')])
    f.text(214, 110, 'page table', 'tm ts')
    for r, (a, b, c) in enumerate([('…', '…', 'b'), ('VPN 0xFC519', 'PPN 0x00152', 'h'), ('…', '…', 'b')]):
        f.box(150, 122 + r * 26, 130, 26, a, c, 'tc' if r == 1 else '')
        f.box(280, 122 + r * 26, 130, 26, b, 'g' if r == 1 else c, 'tc' if r == 1 else '')
    f.poly([(180, 78), (180, 100), (130, 100), (130, 161), (146, 161)], 'la')
    f.head(150, 161, 0, 'la')
    f.text(126, 128, '1  the VPN selects\nthe entry', 'tr ta ts')
    f.poly([(410, 161), (440, 161), (440, 210), (300, 210), (300, 228)], 'lg')
    f.head(300, 232, math.pi / 2, 'lg')
    f.text(448, 186, '2  the entry\ngives the PPN', 'tl tg ts')
    f.arrow(540, 78, 540, 230, 'l d')
    f.text(548, 150, '3  the offset\ndoes not change', 'tl ts')
    f.text(340, 284, 'With 4 KB pages the offset is 12 bits: the last 3 hex digits stay the same.', 'tm ts')
    f.save('09-2.4')

    # 2.6 a two-level page table: configuration 1 of the lesson
    f = Fig(680, 350)
    f.text(340, 16, 'Two-level page table: 8 bits for level 1, 12 bits for level 2, 4 KB pages, 8-byte entries', 'tb')
    f.text(60, 60, 'virtual\naddress', 'tr tm ts')
    bits(f, 70, 42, [('level 1 (8 bits)', 140, 'h'), ('level 2 (12 bits)', 200, 'g'), ('page offset (12 bits)', 200, 'y')])
    f.text(110, 112, 'level-1 table', 'tb ts')
    f.text(110, 128, '256 entries = 2 KB', 'tm ts')
    for r, (lab, c) in enumerate([('no table', 'b'), ('no table', 'b'), ('pointer', 'h'), ('no table', 'b'), ('…', 'b')]):
        f.box(50, 142 + r * 28, 120, 28, lab, c, 'ts tm' if lab != 'pointer' else 'ts tb')
    f.poly([(140, 78), (140, 96), (30, 96), (30, 212), (46, 212)], 'la')
    f.head(50, 212, 0, 'la')
    f.text(262, 112, 'one level-2 table', 'tl tb ts')
    f.text(262, 128, '4096 entries = 32 KB, covers 4096 × 4 KB = 16 MB', 'tl tm ts')
    for r, (lab, c) in enumerate([('…', 'b'), ('PPN', 'g'), ('…', 'b')]):
        f.box(300, 142 + r * 28, 120, 28, lab, c, 'ts tb' if lab == 'PPN' else 'ts')
    f.arrow(170, 212, 296, 158, 'la')
    f.poly([(370, 78), (370, 90), (248, 90), (248, 184), (296, 184)], 'lg')
    f.head(300, 184, 0, 'lg')
    f.arrow(420, 184, 500, 184, 'lg')
    f.text(506, 184, 'PPN + page offset\n= physical address', 'tl ts')
    f.text(110, 312, 'A "no table" entry: that level-2\ntable does not exist.', 'tm ts')
    f.text(450, 258, 'A program that uses 4 MB in one 16 MB range:', 'ts')
    f.text(450, 278, '2 KB + 1 × 32 KB = 34 KB', 'tc tb')
    f.text(450, 298, 'The flat table for the same space is 8 MB.', 'tm ts')
    f.text(450, 318, 'Cost: one more memory access for each level.', 'tm ts')
    f.save('09-2.6')


# ---------- lecture 13: multithreading ----------

def l13():
    # 2.11 the issue slots of a 4-wide processor with two threads
    f = Fig(680, 326)
    f.text(340, 16, 'Issue slots of one 4-wide processor, 8 cycles, two threads (an example)', 'tb')
    a, b = [3, 1, 2, 3, 1, 3, 2, 1], [2, 3, 1, 3, 3, 1, 2, 3]      # an example pattern of ready instructions
    kinds = [('Coarse multithreading', 'change each few cycles', lambda c: (a[c], 0) if c < 4 else (0, b[c])),
             ('Fine multithreading', 'change each cycle', lambda c: (a[c], 0) if c % 2 == 0 else (0, b[c])),
             ('SMT', 'two threads in the same cycle', lambda c: (a[c], min(b[c], 4 - a[c])))]
    for k, (name, sub, fn) in enumerate(kinds):
        x0 = 40 + k * 215
        f.text(x0 + 88, 46, name, 'tb')
        f.text(x0 + 88, 64, sub, 'tm ts')
        used = 0
        for c in range(8):
            na, nb = fn(c)
            used += na + nb
            for r in range(4):
                cls = 'h' if r < na else 'g' if r < na + nb else 'n'
                f.rect(x0 + c * 22, 160 - r * 22, 20, 20, cls, 2)
        f.arrow(x0, 196, x0 + 176, 196, 'lm')
        f.text(x0 + 88, 208, 'cycles', 'tm ts')
        f.text(x0 + 88, 232, '%d of 32 slots used' % used, 'ts tb')
    f.rect(190, 262, 16, 16, 'h', 2), f.text(212, 270, 'thread A', 'tl ts')
    f.rect(300, 262, 16, 16, 'g', 2), f.text(322, 270, 'thread B', 'tl ts')
    f.rect(410, 262, 16, 16, 'n', 2), f.text(432, 270, 'empty slot', 'tl ts')
    f.text(340, 304, 'Coarse and fine: one thread in a cycle, so its empty slots stay empty. SMT fills them from the other thread.', 'tm ts')
    f.save('13-2.11')


if __name__ == '__main__':
    for name, fn in sorted(globals().items()):
        if name[0] == 'l' and name[1:].isdigit():
            fn()
    print(len(os.listdir(OUT)), 'figures in', OUT)
