"""Tiny pure-standard-library raster canvas (no Pillow in the grader).

The scene modules draw with a small ImageDraw-shaped API; this module
implements that subset on a bytearray pixel buffer: filled rectangles,
rounded rectangles, ellipses, polygons, thick lines, arcs and pieslices,
with alpha blending when a colour carries a fourth channel.  Rendering
happens at 2x and is box-downsampled, then encoded as PNG by hand with
zlib/struct/binascii.  Everything is deterministic: same scene, same
bytes, every run.
"""

import binascii
import math
import struct
import zlib


class Canvas:
    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.pixels = bytearray(bytes(background[:3]) * (width * height))

    # -- low level span fill, the one hot path -------------------------
    def _span(self, y, x0, x1, colour):
        if y < 0 or y >= self.height:
            return
        x0 = max(0, int(math.ceil(x0)))
        x1 = min(self.width - 1, int(math.floor(x1)))
        if x1 < x0:
            return
        row = y * self.width * 3
        start = row + x0 * 3
        stop = row + (x1 + 1) * 3
        if len(colour) == 4 and colour[3] < 255:
            alpha = colour[3]
            inv = 255 - alpha
            buf = self.pixels
            for i in range(start, stop, 3):
                buf[i] = (colour[0] * alpha + buf[i] * inv) // 255
                buf[i + 1] = (colour[1] * alpha + buf[i + 1] * inv) // 255
                buf[i + 2] = (colour[2] * alpha + buf[i + 2] * inv) // 255
        else:
            self.pixels[start:stop] = bytes(colour[:3]) * (x1 - x0 + 1)

    def pixel(self, x, y):
        i = (y * self.width + x) * 3
        return tuple(self.pixels[i:i + 3])

    # -- shapes ---------------------------------------------------------
    def rectangle(self, box, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = box
        if fill is not None:
            for y in range(int(y0), int(y1) + 1):
                self._span(y, x0, x1, fill)
        if outline is not None:
            self._outline_box(x0, y0, x1, y1, outline, width)

    def _outline_box(self, x0, y0, x1, y1, colour, width):
        for k in range(int(width)):
            self._span(int(y0) + k, x0, x1, colour)
            self._span(int(y1) - k, x0, x1, colour)
            for y in range(int(y0), int(y1) + 1):
                self._span(y, x0 + k, x0 + k, colour)
                self._span(y, x1 - k, x1 - k, colour)

    def ellipse(self, box, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = box
        if outline is not None and fill is None:
            self._ellipse_rows(x0, y0, x1, y1, outline)
            inset = max(1, int(width))
            self._ellipse_rows(x0 + inset, y0 + inset, x1 - inset,
                               y1 - inset, self._sample_centre(x0, y0, x1, y1))
            return
        if outline is not None:
            self._ellipse_rows(x0, y0, x1, y1, outline)
            inset = max(1, int(width))
            self._ellipse_rows(x0 + inset, y0 + inset, x1 - inset,
                               y1 - inset, fill)
        elif fill is not None:
            self._ellipse_rows(x0, y0, x1, y1, fill)

    def _sample_centre(self, x0, y0, x1, y1):
        # Colour just inside the top edge: what an outline-only ellipse
        # should reveal in its hollow middle.
        cx = min(self.width - 1, max(0, int((x0 + x1) / 2)))
        cy = min(self.height - 1, max(0, int(y0) - 2))
        return self.pixel(cx, cy)

    def _ellipse_rows(self, x0, y0, x1, y1, colour):
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        rx, ry = max(0.5, (x1 - x0) / 2.0), max(0.5, (y1 - y0) / 2.0)
        for y in range(int(math.floor(cy - ry)), int(math.ceil(cy + ry)) + 1):
            t = (y - cy) / ry
            if abs(t) > 1.0:
                continue
            half = rx * math.sqrt(1.0 - t * t)
            self._span(y, cx - half, cx + half, colour)

    def rounded_rectangle(self, box, radius=0, fill=None, outline=None,
                          width=1):
        x0, y0, x1, y1 = box
        r = max(0.0, min(float(radius), (x1 - x0) / 2.0, (y1 - y0) / 2.0))
        if outline is not None:
            self._rounded_rows(x0, y0, x1, y1, r, outline)
            inset = max(1, int(width))
            inner = fill if fill is not None else self._sample_centre(
                x0, y0, x1, y1)
            self._rounded_rows(x0 + inset, y0 + inset, x1 - inset,
                               y1 - inset, max(0.0, r - inset), inner)
        elif fill is not None:
            self._rounded_rows(x0, y0, x1, y1, r, fill)

    def _rounded_rows(self, x0, y0, x1, y1, r, colour):
        for y in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
            if y < y0 + r:
                dy = (y0 + r) - y
            elif y > y1 - r:
                dy = y - (y1 - r)
            else:
                dy = 0.0
            if dy > r:
                continue
            inset = r - math.sqrt(max(0.0, r * r - dy * dy)) if r else 0.0
            self._span(y, x0 + inset, x1 - inset, colour)

    def polygon(self, points, fill=None, outline=None, width=1):
        pts = [(float(x), float(y)) for x, y in points]
        if fill is not None:
            self._polygon_fill(pts, fill)
        if outline is not None:
            for i in range(len(pts)):
                self.line([pts[i], pts[(i + 1) % len(pts)]],
                          fill=outline, width=max(1, width))

    def _polygon_fill(self, pts, colour):
        ys = [p[1] for p in pts]
        for y in range(int(math.floor(min(ys))),
                       int(math.ceil(max(ys))) + 1):
            nodes = []
            for i in range(len(pts)):
                ax, ay = pts[i]
                bx, by = pts[(i + 1) % len(pts)]
                if (ay <= y < by) or (by <= y < ay):
                    nodes.append(ax + (y - ay) * (bx - ax) / (by - ay))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._span(y, nodes[i], nodes[i + 1], colour)

    def line(self, points, fill=None, width=1):
        if fill is None:
            return
        if isinstance(points[0], (int, float)):
            points = [(points[i], points[i + 1])
                      for i in range(0, len(points) - 1, 2)]
        half = max(0.5, width / 2.0)
        for i in range(len(points) - 1):
            ax, ay = points[i]
            bx, by = points[i + 1]
            dx, dy = bx - ax, by - ay
            length = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / length * half, dx / length * half
            self._polygon_fill(
                [(ax + nx, ay + ny), (bx + nx, by + ny),
                 (bx - nx, by - ny), (ax - nx, ay - ny)], fill)
            self._ellipse_rows(ax - half, ay - half, ax + half,
                               ay + half, fill)
            self._ellipse_rows(bx - half, by - half, bx + half,
                               by + half, fill)

    def arc(self, box, start=0, end=360, fill=None, width=1):
        if fill is None:
            return
        x0, y0, x1, y1 = box
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        rx, ry = (x1 - x0) / 2.0, (y1 - y0) / 2.0
        sweep = (end - start) % 360 or 360
        steps = max(24, int(sweep * max(rx, ry) / 90.0))
        half = max(0.5, width / 2.0)
        for i in range(steps + 1):
            a = math.radians(start + sweep * i / steps)
            px, py = cx + rx * math.cos(a), cy + ry * math.sin(a)
            self._ellipse_rows(px - half, py - half, px + half,
                               py + half, fill)

    def pieslice(self, box, start=0, end=360, fill=None, outline=None,
                 width=1):
        x0, y0, x1, y1 = box
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        rx, ry = (x1 - x0) / 2.0, (y1 - y0) / 2.0
        sweep = (end - start) % 360 or 360
        steps = max(24, int(sweep / 3))
        fan = [(cx, cy)]
        for i in range(steps + 1):
            a = math.radians(start + sweep * i / steps)
            fan.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        if fill is not None:
            self._polygon_fill(fan, fill)
        if outline is not None:
            self.arc(box, start=start, end=end, fill=outline, width=width)

    # -- output ----------------------------------------------------------
    def downsample(self, factor):
        """Box-average downsample; returns a new Canvas."""
        w, h = self.width // factor, self.height // factor
        out = Canvas(w, h, (0, 0, 0))
        src, dst = self.pixels, out.pixels
        stride = self.width * 3
        area = factor * factor
        for y in range(h):
            base = y * factor * stride
            for x in range(w):
                i = base + x * factor * 3
                j = (y * w + x) * 3
                for c in range(3):
                    total = 0
                    for dy in range(factor):
                        row = i + dy * stride + c
                        for dx in range(factor):
                            total += src[row + dx * 3]
                    dst[j + c] = (total + area // 2) // area
        return out

    def png_bytes(self):
        """Encode as an 8-bit RGB PNG, filter 0 rows, zlib level 9."""
        raw = bytearray()
        stride = self.width * 3
        for y in range(self.height):
            raw.append(0)
            raw += self.pixels[y * stride:(y + 1) * stride]

        def chunk(kind, data):
            body = kind + data
            return (struct.pack(">I", len(data)) + body
                    + struct.pack(">I", binascii.crc32(body) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", self.width, self.height,
                           8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))
