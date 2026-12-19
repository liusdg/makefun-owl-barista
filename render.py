"""Tiny standard-library raster painter for the four picture bounties.

No third-party modules, no network, no I/O beyond the final PNG write.
The whole picture is drawn as flat shapes at 1024x1024 and written as PNG.
"""

import math
import os
import struct
import zlib

W = H = 1024
CREAM = (255, 244, 218)
COCOA = (126, 78, 52)
DARK = (48, 35, 32)
WHITE = (255, 255, 255)
TEAL = (38, 122, 126)


class Canvas:
    def __init__(self):
        self.buf = bytearray(W * H * 3)

    def px(self, x, y, color):
        x = int(x)
        y = int(y)
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, int(y0)), min(H, int(y1))):
            row = y * W * 3
            for x in range(max(0, int(x0)), min(W, int(x1))):
                i = row + x * 3
                self.buf[i:i + 3] = bytes(color)

    def ellipse(self, cx, cy, rx, ry, color):
        if rx <= 0 or ry <= 0:
            return
        for y in range(max(0, int(cy - ry)), min(H, int(cy + ry) + 1)):
            dy = (y - cy) / ry
            dx = rx * math.sqrt(max(0.0, 1 - dy * dy))
            row = y * W * 3
            for x in range(max(0, int(cx - dx)), min(W, int(cx + dx) + 1)):
                i = row + x * 3
                self.buf[i:i + 3] = bytes(color)

    def ring(self, cx, cy, radius, thick, color):
        for y in range(max(0, int(cy - radius - thick)), min(H, int(cy + radius + thick) + 1)):
            for x in range(max(0, int(cx - radius - thick)), min(W, int(cx + radius + thick) + 1)):
                d = math.hypot(x - cx, y - cy)
                if radius - thick <= d <= radius:
                    self.px(x, y, color)

    def poly(self, points, color):
        ys = [p[1] for p in points]
        for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
            xs = []
            for i in range(len(points)):
                a = points[i]
                b = points[(i + 1) % len(points)]
                if (a[1] <= y < b[1]) or (b[1] <= y < a[1]):
                    t = (y - a[1]) / (b[1] - a[1])
                    xs.append(a[0] + t * (b[0] - a[0]))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(xs[k], y, xs[k + 1] + 1, y + 1, color)

    def line(self, x0, y0, x1, y1, width, color):
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for s in range(steps + 1):
            t = s / steps
            self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                         width / 2, width / 2, color)

    def gradient(self, top, bottom):
        for y in range(H):
            t = y / H
            c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
            self.rect(0, y, W, y + 1, c)

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        raw = bytearray()
        for y in range(H):
            raw.append(0)
            raw += self.buf[y * W * 3:(y + 1) * W * 3]
        def chunk(tag, data):
            return (struct.pack('>I', len(data)) + tag + data +
                    struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff))
        png = (b'\x89PNG\r\n\x1a\n' +
               chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) +
               chunk(b'IDAT', zlib.compress(bytes(raw), 9)) +
               chunk(b'IEND', b''))
        with open(path, 'wb') as f:
            f.write(png)


def draw_owl(c):
    c.gradient((246, 222, 176), (196, 150, 109))
    c.rect(0, 720, W, H, (150, 104, 72))
    c.rect(0, 716, W, 726, (106, 70, 48))
    for x in (90, 300, 740, 940):
        c.ellipse(x, 180, 62, 62, (232, 190, 122))
    c.ellipse(512, 660, 330, 120, (112, 76, 52))
    c.ellipse(512, 470, 214, 226, COCOA)
    for a in range(6):
        ang = -2.5 + a * 0.28
        c.ellipse(512 + math.cos(ang) * 200, 430 + math.sin(ang) * 190,
                  34, 52, (147, 96, 62))
    c.poly([(354, 470), (670, 470), (622, 700), (402, 700)], TEAL)
    c.rect(438, 490, 586, 510, (255, 236, 186))
    c.ellipse(512, 300, 196, 178, COCOA)
    c.poly([(330, 214), (400, 96), (470, 208)], COCOA)
    c.poly([(554, 208), (624, 96), (694, 214)], COCOA)
    c.ellipse(438, 300, 74, 78, WHITE)
    c.ellipse(586, 300, 74, 78, WHITE)
    c.ellipse(442, 310, 36, 38, DARK)
    c.ellipse(590, 310, 36, 38, DARK)
    c.line(366, 292, 512, 294, 22, COCOA)
    c.ellipse(598, 302, 58, 24, COCOA)
    c.poly([(494, 342), (530, 342), (512, 380)], (238, 176, 62))
    c.ellipse(512, 676, 128, 42, (250, 244, 226))
    c.ellipse(512, 674, 108, 32, (116, 72, 46))
    c.ellipse(486, 662, 32, 15, WHITE)
    c.ellipse(530, 674, 26, 12, WHITE)
    c.poly([(500, 682), (516, 686), (506, 712)], WHITE)
    c.line(320, 520, 430, 624, 46, COCOA)
    c.line(704, 520, 600, 624, 46, COCOA)
    c.poly([(690, 400), (780, 426), (744, 520), (648, 492)], (206, 214, 220))
    c.line(716, 512, 620, 642, 18, WHITE)
    c.line(650, 620, 600, 658, 12, WHITE)


def draw_catclock(c):
    c.gradient((236, 226, 208), (156, 154, 150))
    c.rect(0, 760, W, H, (124, 112, 104))
    c.ellipse(520, 560, 370, 180, (235, 146, 54))
    c.ellipse(520, 442, 190, 168, (245, 162, 68))
    c.poly([(344, 330), (386, 236), (452, 330)], (235, 146, 54))
    c.poly([(586, 330), (652, 236), (700, 330)], (235, 146, 54))
    for p in ((420, 452), (620, 452)):
        c.ellipse(p[0], p[1], 40, 16, WHITE)
        c.ellipse(p[0], p[1] + 6, 13, 10, DARK)
    c.line(404, 420, 436, 420, 10, DARK)
    c.line(604, 420, 636, 420, 10, DARK)
    c.poly([(494, 500), (546, 500), (520, 526)], (206, 106, 92))
    c.ellipse(140, 470, 150, 150, (216, 88, 48))
    c.ellipse(140, 470, 112, 112, (252, 232, 198))
    c.line(140, 470, 140, 396, 12, DARK)
    c.line(140, 470, 196, 492, 10, DARK)
    c.ellipse(50, 356, 60, 50, (216, 88, 48))
    c.ellipse(230, 356, 60, 50, (216, 88, 48))
    c.line(20, 300, 60, 330, 12, DARK)
    c.line(260, 300, 220, 330, 12, DARK)
    c.line(140, 196, 140, 244, 12, DARK)
    c.line(98, 214, 124, 250, 12, DARK)
    c.line(182, 214, 156, 250, 12, DARK)
    c.line(300, 610, 410, 560, 22, (216, 88, 48))
    c.ellipse(760, 700, 190, 90, (244, 158, 70))
    c.ellipse(760, 620, 140, 120, (244, 158, 70))
    c.poly([(646, 544), (674, 494), (714, 542)], (244, 158, 70))
    c.poly([(806, 542), (846, 494), (874, 544)], (244, 158, 70))
    for x in (716, 804):
        c.ellipse(x, 616, 30, 12, DARK)
        c.line(x - 34, 590, x + 34, 590, 9, DARK)
    c.poly([(756, 656), (784, 656), (770, 676)], (206, 106, 92))
    for k in range(4):
        c.ellipse(940 - k * 12, 300 - k * 46, 14 + k * 6, 10 + k * 4,
                  (244, 244, 240))


def draw_patch(c):
    c.gradient((22, 28, 48), (58, 40, 70))
    c.ring(512, 512, 440, 26, (226, 186, 96))
    c.ring(512, 512, 400, 8, (142, 216, 226))
    c.ellipse(512, 512, 388, 388, (26, 38, 62))
    for i in range(12):
        a = i * math.pi / 6
        x = 512 + math.cos(a) * 348
        y = 512 + math.sin(a) * 348
        c.ellipse(x, y, 9, 9, (226, 186, 96))
    c.ellipse(760, 280, 64, 64, (250, 240, 196))
    c.ellipse(786, 262, 58, 58, (26, 38, 62))
    c.poly([(360, 700), (664, 700), (620, 810), (404, 810)], (44, 92, 108))
    c.rect(410, 420, 614, 636, (96, 196, 210))
    c.ellipse(512, 348, 112, 104, (168, 218, 226))
    c.rect(446, 330, 578, 366, (18, 34, 52))
    c.ellipse(486, 348, 20, 16, (250, 214, 96))
    c.ellipse(540, 348, 20, 16, (250, 214, 96))
    c.rect(452, 420, 572, 452, (226, 186, 96))
    c.line(360, 500, 280, 570, 30, (96, 196, 210))
    c.line(664, 500, 744, 570, 30, (96, 196, 210))
    c.ellipse(280, 570, 42, 42, (226, 186, 96))
    c.ellipse(744, 570, 42, 42, (226, 186, 96))
    c.poly([(512, 636), (560, 700), (464, 700)], (226, 186, 96))
    for y in (740, 770):
        c.rect(420, y, 604, y + 12, (142, 216, 226))


def draw_keyboard(c):
    c.gradient((28, 44, 68), (12, 20, 34))
    c.rect(520, 120, 1010, 560, (68, 214, 236))
    c.rect(546, 146, 984, 534, (24, 72, 104))
    for row in range(6):
        for col in range(7):
            x = 566 + col * 59 + (row % 2) * 16
            y = 168 + row * 60
            tone = (90 + (row * 23 + col * 11) % 90, 190, 220)
            c.rect(x, y, x + 44, y + 38, tone)
            c.rect(x + 4, y + 4, x + 40, y + 8, (238, 252, 255))
    c.rect(0, 600, W, H, (72, 78, 96))
    for row in range(4):
        for col in range(14):
            x = 24 + col * 72
            y = 680 + row * 78
            c.rect(x, y, x + 62, y + 60, (206, 210, 220))
            c.rect(x + 5, y + 5, x + 57, y + 52, (238, 240, 244))
    c.ellipse(430, 470, 250, 270, (72, 60, 54))
    c.poly([(270, 330), (324, 200), (410, 310)], (72, 60, 54))
    c.poly([(480, 310), (566, 200), (620, 330)], (72, 60, 54))
    c.ellipse(352, 442, 58, 66, WHITE)
    c.ellipse(528, 442, 58, 66, WHITE)
    c.ellipse(360, 454, 27, 34, DARK)
    c.ellipse(536, 454, 27, 34, DARK)
    c.ellipse(352, 440, 10, 12, WHITE)
    c.ellipse(528, 440, 10, 12, WHITE)
    c.poly([(416, 510), (476, 510), (446, 544)], (226, 138, 130))
    c.line(390, 560, 358, 582, 8, (226, 226, 226))
    c.line(476, 560, 512, 584, 8, (226, 226, 226))
    c.ellipse(300, 690, 88, 56, (96, 80, 70))
    c.line(330, 660, 286, 716, 18, (96, 80, 70))


SCENES = {
    'owl': draw_owl,
    'catclock': draw_catclock,
    'patch': draw_patch,
    'keyboard': draw_keyboard,
}


def render(scene, path):
    canvas = Canvas()
    SCENES[scene](canvas)
    canvas.save(path)
