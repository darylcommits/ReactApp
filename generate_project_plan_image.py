#!/usr/bin/env python3
"""
Generate a PNG org-chart style image for the Campus Lost & Found project phases.
The output file will be written to /workspace/campus-lost-found-project-plan.png
"""

from PIL import Image, ImageDraw, ImageFont
from typing import Tuple, Dict
import os


def load_font(preferred: str, size: int) -> ImageFont.FreeTypeFont:
    """Load a truetype font if available, otherwise fall back to default bitmap font."""
    # Try common system paths for DejaVu fonts or the provided path
    candidates = [
        preferred,
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
    ]
    for path in candidates:
        if path and os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def draw_box(draw: ImageDraw.ImageDraw, xy: Tuple[int, int, int, int], title: str, subtitle: str,
             fill: Tuple[int, int, int], title_fill: Tuple[int, int, int], subtitle_fill: Tuple[int, int, int],
             title_font: ImageFont.ImageFont, subtitle_font: ImageFont.ImageFont) -> None:
    x1, y1, x2, y2 = xy
    radius = 18
    try:
        draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=(200, 200, 200), width=3)
    except Exception:
        # Fallback for very old Pillow without rounded_rectangle
        draw.rectangle(xy, fill=fill, outline=(200, 200, 200), width=3)

    # Title text centered
    title_w, title_h = draw.textbbox((0, 0), title, font=title_font)[2:4]
    subtitle_w, subtitle_h = draw.textbbox((0, 0), subtitle, font=subtitle_font)[2:4]

    box_w = x2 - x1
    box_h = y2 - y1

    title_x = x1 + (box_w - title_w) // 2
    title_y = y1 + (box_h // 2 - title_h)
    subtitle_x = x1 + (box_w - subtitle_w) // 2
    subtitle_y = title_y + title_h + 6

    draw.text((title_x, title_y), title, font=title_font, fill=title_fill)
    draw.text((subtitle_x, subtitle_y), subtitle, font=subtitle_font, fill=subtitle_fill)


def center_bottom(xy: Tuple[int, int, int, int]) -> Tuple[int, int]:
    x1, y1, x2, y2 = xy
    return (x1 + (x2 - x1) // 2, y2)


def center_top(xy: Tuple[int, int, int, int]) -> Tuple[int, int]:
    x1, y1, x2, y2 = xy
    return (x1 + (x2 - x1) // 2, y1)


def connect(draw: ImageDraw.ImageDraw, a: Tuple[int, int], b: Tuple[int, int], color=(70, 90, 120)) -> None:
    ax, ay = a
    bx, by = b
    # Draw a simple elbow connector: vertical from a to midpoint, horizontal to bx, vertical to b
    mid_y = (ay + by) // 2
    draw.line([(ax, ay), (ax, mid_y)], fill=color, width=6)
    draw.line([(ax, mid_y), (bx, mid_y)], fill=color, width=6)
    draw.line([(bx, mid_y), (bx, by)], fill=color, width=6)


def generate(output_path: str) -> None:
    width, height = 2000, 1400
    bg_color = (248, 244, 239)  # warm neutral background
    im = Image.new("RGB", (width, height), bg_color)
    draw = ImageDraw.Draw(im)

    # Fonts
    heading_font = load_font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
    sub_font = load_font("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
    title_font = load_font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    subtitle_font = load_font("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)

    # Title
    title_text = "Campus Lost & Found Website"
    sub_text = "Project Phases"
    tbox = draw.textbbox((0, 0), title_text, font=heading_font)
    tw = tbox[2] - tbox[0]
    th = tbox[3] - tbox[1]
    draw.text(((width - tw) // 2, 36), title_text, font=heading_font, fill=(44, 62, 80))
    sbox = draw.textbbox((0, 0), sub_text, font=sub_font)
    sw = sbox[2] - sbox[0]
    draw.text(((width - sw) // 2, 36 + th + 6), sub_text, font=sub_font, fill=(90, 105, 120))

    # Root node (Project)
    root_w, root_h = 560, 110
    root_x = (width - root_w) // 2
    root_y = 150
    root_box = (root_x, root_y, root_x + root_w, root_y + root_h)
    draw_box(
        draw,
        root_box,
        title="Project",
        subtitle="Campus Lost & Found",
        fill=(192, 230, 224),
        title_fill=(33, 47, 60),
        subtitle_fill=(70, 90, 110),
        title_font=title_font,
        subtitle_font=subtitle_font,
    )

    # Phase definitions
    phases = [
        ("Phase 1", "Planning & Setup"),
        ("Phase 2", "DB & Backend Foundation"),
        ("Phase 3", "Frontend - Public"),
        ("Phase 4", "Admin Panel"),
        ("Phase 5", "Integration & Advanced"),
        ("Phase 6", "Testing & QA"),
        ("Phase 7", "Deployment & Launch"),
        ("Phase 8", "Post-Launch Support"),
    ]

    # Color palette similar to the sample image (pastel)
    palette = [
        (152, 193, 217),  # blue
        (250, 180, 186),  # pink
        (255, 208, 143),  # orange
        (186, 220, 88),   # green
        (223, 161, 177),  # mauve
        (165, 177, 194),  # gray-blue
        (255, 159, 67),   # orange deeper
        (126, 214, 223),  # teal
    ]

    # Layout rows: 3 - 2 - 3
    node_w, node_h = 360, 110
    row_ys = [380, 600, 820]
    row_counts = [3, 2, 3]

    # Compute x positions for each row evenly spaced
    def compute_row_xs(count: int) -> Tuple[int, ...]:
        margin = 100
        total_w = count * node_w + (count - 1) * 140
        start_x = (width - total_w) // 2
        return tuple(start_x + i * (node_w + 140) for i in range(count))

    row_xs = [compute_row_xs(c) for c in row_counts]

    boxes: Dict[str, Tuple[int, int, int, int]] = {}

    # Draw nodes and store boxes
    phase_index = 0
    for row_idx, count in enumerate(row_counts):
        for col_idx in range(count):
            if phase_index >= len(phases):
                break
            title, subtitle = phases[phase_index]
            x = row_xs[row_idx][col_idx]
            y = row_ys[row_idx]
            box = (x, y, x + node_w, y + node_h)
            color = palette[phase_index % len(palette)]
            draw_box(
                draw,
                box,
                title=title,
                subtitle=subtitle,
                fill=color,
                title_fill=(40, 40, 40),
                subtitle_fill=(60, 60, 60),
                title_font=title_font,
                subtitle_font=subtitle_font,
            )
            boxes[title] = box
            phase_index += 1

    # Connectors from root to first row
    for key in ["Phase 1", "Phase 2", "Phase 3"]:
        connect(draw, center_bottom(root_box), center_top(boxes[key]))

    # Connectors between rows 1->2 and 2->3 (sequential style)
    for (parent, child) in [("Phase 2", "Phase 4"), ("Phase 2", "Phase 5"),
                            ("Phase 5", "Phase 6"), ("Phase 5", "Phase 7"), ("Phase 5", "Phase 8")]:
        connect(draw, center_bottom(boxes[parent]), center_top(boxes[child]))

    # Footer
    footer = "MVP: Submit items, Admin approvals, Public listings, Basic search"
    fb = draw.textbbox((0, 0), footer, font=sub_font)
    fw = fb[2] - fb[0]
    draw.text(((width - fw) // 2, height - 60), footer, font=sub_font, fill=(80, 90, 100))

    im.save(output_path)
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    out = "/workspace/campus-lost-found-project-plan.png"
    generate(out)

