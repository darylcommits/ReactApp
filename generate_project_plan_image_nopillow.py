#!/usr/bin/env python3
"""
Pure-Python PNG generator for Campus Lost & Found project phases.
No external dependencies (uses only the Python standard library).
Writes /workspace/campus-lost-found-project-plan.png
"""

from __future__ import annotations

import os
import struct
import zlib
from typing import Dict, List, Tuple


Color = Tuple[int, int, int, int]


def clamp(value: int, lo: int, hi: int) -> int:
    return lo if value < lo else hi if value > hi else value


class SimpleImage:
    def __init__(self, width: int, height: int, bg: Color = (255, 255, 255, 255)) -> None:
        self.width = width
        self.height = height
        r, g, b, a = bg
        self.pixels = bytearray([r, g, b, a] * (width * height))

    def _index(self, x: int, y: int) -> int:
        return (y * self.width + x) * 4

    def set_pixel(self, x: int, y: int, color: Color) -> None:
        if not (0 <= x < self.width and 0 <= y < self.height):
            return
        r, g, b, a = color
        i = self._index(x, y)
        self.pixels[i] = r
        self.pixels[i + 1] = g
        self.pixels[i + 2] = b
        self.pixels[i + 3] = a

    def fill_rect(self, x: int, y: int, w: int, h: int, color: Color) -> None:
        x2 = x + w
        y2 = y + h
        if x >= self.width or y >= self.height or x2 <= 0 or y2 <= 0:
            return
        x = max(0, x)
        y = max(0, y)
        x2 = min(self.width, x2)
        y2 = min(self.height, y2)
        r, g, b, a = color
        for yy in range(y, y2):
            row = (yy * self.width + x) * 4
            for xx in range(x, x2):
                i = row + (xx - x) * 4
                self.pixels[i] = r
                self.pixels[i + 1] = g
                self.pixels[i + 2] = b
                self.pixels[i + 3] = a

    def rect(self, x: int, y: int, w: int, h: int, color: Color, thickness: int = 2) -> None:
        # top
        self.fill_rect(x, y, w, thickness, color)
        # bottom
        self.fill_rect(x, y + h - thickness, w, thickness, color)
        # left
        self.fill_rect(x, y, thickness, h, color)
        # right
        self.fill_rect(x + w - thickness, y, thickness, h, color)

    def line_h(self, x1: int, x2: int, y: int, color: Color, thickness: int = 4) -> None:
        if x2 < x1:
            x1, x2 = x2, x1
        self.fill_rect(x1, y - thickness // 2, x2 - x1 + 1, thickness, color)

    def line_v(self, x: int, y1: int, y2: int, color: Color, thickness: int = 4) -> None:
        if y2 < y1:
            y1, y2 = y2, y1
        self.fill_rect(x - thickness // 2, y1, thickness, y2 - y1 + 1, color)

    def save_png(self, path: str) -> None:
        # Build PNG chunks
        def chunk(typ: bytes, data: bytes) -> bytes:
            return struct.pack(
                ">I", len(data)
            ) + typ + data + struct.pack(
                ">I", zlib.crc32(typ + data) & 0xFFFFFFFF
            )

        sig = b"\x89PNG\r\n\x1a\n"
        ihdr = struct.pack(
            ">IIBBBBB",
            self.width,
            self.height,
            8,  # bit depth
            6,  # RGBA
            0,
            0,
            0,
        )
        # Add filter byte 0 for each row
        scanlines = bytearray()
        rowbytes = self.width * 4
        for y in range(self.height):
            scanlines.append(0)
            start = y * rowbytes
            scanlines.extend(self.pixels[start : start + rowbytes])

        compressed = zlib.compress(bytes(scanlines), level=9)
        data = sig + chunk(b"IHDR", ihdr) + chunk(b"IDAT", compressed) + chunk(b"IEND", b"")
        with open(path, "wb") as f:
            f.write(data)


# 5x7 bitmap font for uppercase letters, digits, and a few symbols
# Each glyph: list of 7 integers, 5 LSB used for columns (left-to-right)
FONT_5x7: Dict[str, List[int]] = {
    " ": [0, 0, 0, 0, 0, 0, 0],
    "-": [0, 0, 0b01110, 0, 0, 0, 0],
    "&": [0b01100, 0b10010, 0b10100, 0b01000, 0b10101, 0b10010, 0b01101],
    "0": [0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110],
    "1": [0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110],
    "2": [0b01110, 0b10001, 0b00001, 0b00010, 0b00100, 0b01000, 0b11111],
    "3": [0b11110, 0b00001, 0b00001, 0b01110, 0b00001, 0b00001, 0b11110],
    "4": [0b10010, 0b10010, 0b10010, 0b11111, 0b00010, 0b00010, 0b00010],
    "5": [0b11111, 0b10000, 0b10000, 0b11110, 0b00001, 0b00001, 0b11110],
    "6": [0b01110, 0b10000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110],
    "7": [0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b10000],
    "8": [0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110],
    "9": [0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00001, 0b01110],
    "A": [0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001],
    "B": [0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110],
    "C": [0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110],
    "D": [0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110],
    "E": [0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111],
    "F": [0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000],
    "G": [0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01110],
    "H": [0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001],
    "I": [0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110],
    "J": [0b00001, 0b00001, 0b00001, 0b00001, 0b10001, 0b10001, 0b01110],
    "K": [0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001],
    "L": [0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111],
    "M": [0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001],
    "N": [0b10001, 0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001],
    "O": [0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110],
    "P": [0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000],
    "Q": [0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101],
    "R": [0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001],
    "S": [0b01110, 0b10001, 0b10000, 0b01110, 0b00001, 0b10001, 0b01110],
    "T": [0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100],
    "U": [0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110],
    "V": [0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b01010, 0b00100],
    "W": [0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b11011, 0b10001],
    "X": [0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001],
    "Y": [0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100],
    "Z": [0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111],
}


def draw_char(img: SimpleImage, ch: str, x: int, y: int, color: Color, scale: int = 3) -> int:
    glyph = FONT_5x7.get(ch.upper())
    if glyph is None:
        glyph = FONT_5x7[" "]
    for row, bits in enumerate(glyph):
        for col in range(5):
            if bits & (1 << (4 - col)):
                img.fill_rect(x + col * scale, y + row * scale, scale, scale, color)
    return 5 * scale


def draw_text(img: SimpleImage, text: str, x: int, y: int, color: Color, scale: int = 3, spacing: int = 1) -> int:
    xpos = x
    for i, ch in enumerate(text):
        adv = draw_char(img, ch, xpos, y, color, scale)
        xpos += adv + spacing * scale
    return xpos - x


def measure_text(text: str, scale: int = 3, spacing: int = 1) -> int:
    width = 0
    for ch in text:
        width += 5 * scale + spacing * scale
    return max(0, width - spacing * scale)


def draw_centered_text(img: SimpleImage, text: str, cx: int, y: int, color: Color, scale: int = 3) -> None:
    text = text.upper()
    w = measure_text(text, scale)
    draw_text(img, text, cx - w // 2, y, color, scale)


def draw_box(img: SimpleImage, x: int, y: int, w: int, h: int, title: str, subtitle: str, fill: Color,
             border: Color, text_color: Color) -> Tuple[int, int, int, int]:
    img.fill_rect(x, y, w, h, fill)
    img.rect(x, y, w, h, border, thickness=4)
    # Title and subtitle centered
    draw_centered_text(img, title, x + w // 2, y + h // 2 - 24, text_color, scale=3)
    draw_centered_text(img, subtitle, x + w // 2, y + h // 2 + 6, text_color, scale=2)
    return (x, y, x + w, y + h)


def center_bottom(box: Tuple[int, int, int, int]) -> Tuple[int, int]:
    x1, y1, x2, y2 = box
    return (x1 + (x2 - x1) // 2, y2)


def center_top(box: Tuple[int, int, int, int]) -> Tuple[int, int]:
    x1, y1, x2, y2 = box
    return (x1 + (x2 - x1) // 2, y1)


def connect(img: SimpleImage, a: Tuple[int, int], b: Tuple[int, int], color: Color) -> None:
    ax, ay = a
    bx, by = b
    mid_y = (ay + by) // 2
    img.line_v(ax, ay, mid_y, color, thickness=6)
    img.line_h(ax, bx, mid_y, color, thickness=6)
    img.line_v(bx, mid_y, by, color, thickness=6)


def generate(output_path: str) -> None:
    width, height = 2000, 1300
    bg = (248, 244, 239, 255)
    img = SimpleImage(width, height, bg)

    dark = (44, 62, 80, 255)
    muted = (90, 105, 120, 255)
    border = (200, 200, 200, 255)

    # Title
    draw_centered_text(img, "CAMPUS LOST & FOUND WEBSITE", width // 2, 36, dark, scale=4)
    draw_centered_text(img, "PROJECT PHASES", width // 2, 36 + 4 * 7 + 10, muted, scale=3)

    # Root box
    root_w, root_h = 560, 120
    root_x = (width - root_w) // 2
    root_y = 170
    root_box = draw_box(
        img,
        root_x,
        root_y,
        root_w,
        root_h,
        title="PROJECT",
        subtitle="CAMPUS LOST & FOUND",
        fill=(192, 230, 224, 255),
        border=border,
        text_color=(30, 30, 30, 255),
    )

    # Phases
    phases = [
        ("PHASE 1", "PLANNING & SETUP"),
        ("PHASE 2", "DB & BACKEND"),
        ("PHASE 3", "FRONTEND - PUBLIC"),
        ("PHASE 4", "ADMIN PANEL"),
        ("PHASE 5", "INTEGRATION & ADVANCED"),
        ("PHASE 6", "TESTING & QA"),
        ("PHASE 7", "DEPLOYMENT & LAUNCH"),
        ("PHASE 8", "POST-LAUNCH SUPPORT"),
    ]

    colors = [
        (152, 193, 217, 255),
        (250, 180, 186, 255),
        (255, 208, 143, 255),
        (186, 220, 88, 255),
        (223, 161, 177, 255),
        (165, 177, 194, 255),
        (255, 159, 67, 255),
        (126, 214, 223, 255),
    ]

    node_w, node_h = 360, 110
    row_ys = [400, 620, 840]
    row_counts = [3, 2, 3]

    def row_xs(count: int) -> Tuple[int, ...]:
        total_w = count * node_w + (count - 1) * 140
        start_x = (width - total_w) // 2
        return tuple(start_x + i * (node_w + 140) for i in range(count))

    xs = [row_xs(c) for c in row_counts]

    boxes: Dict[str, Tuple[int, int, int, int]] = {}
    idx = 0
    for row, count in enumerate(row_counts):
        for col in range(count):
            if idx >= len(phases):
                break
            title, subtitle = phases[idx]
            x = xs[row][col]
            y = row_ys[row]
            box = draw_box(
                img,
                x,
                y,
                node_w,
                node_h,
                title=title,
                subtitle=subtitle,
                fill=colors[idx % len(colors)],
                border=border,
                text_color=(25, 25, 25, 255),
            )
            boxes[title] = box
            idx += 1

    link_color = (70, 90, 120, 255)
    for key in ["PHASE 1", "PHASE 2", "PHASE 3"]:
        connect(img, center_bottom(root_box), center_top(boxes[key]), link_color)

    for parent, child in [
        ("PHASE 2", "PHASE 4"),
        ("PHASE 2", "PHASE 5"),
        ("PHASE 5", "PHASE 6"),
        ("PHASE 5", "PHASE 7"),
        ("PHASE 5", "PHASE 8"),
    ]:
        connect(img, center_bottom(boxes[parent]), center_top(boxes[child]), link_color)

    # Footer
    footer = "MVP: SUBMIT ITEMS, ADMIN APPROVALS, PUBLIC LISTINGS, BASIC SEARCH"
    draw_centered_text(img, footer, width // 2, height - 60, muted, scale=2)

    img.save_png(output_path)
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    out = "/workspace/campus-lost-found-project-plan.png"
    generate(out)

