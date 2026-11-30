"""Render the profile desktop. Run once, commit the PNGs."""

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 3
W, H = 1680, 640
SW, SH = W * S, H * S

UI = r"C:\Windows\Fonts\segoeui.ttf"
B = r"C:\Windows\Fonts\segoeuib.ttf"
SB = r"C:\Windows\Fonts\seguisb.ttf"

NAVY = (7, 26, 58)
INK = (10, 22, 48)
BLUE = (12, 82, 205)
BLUE_DEEP = (8, 66, 196)
LUNA = (236, 233, 216)
PANEL = (247, 244, 232)
LINE = (172, 168, 153)
MUTED = (70, 78, 92)


def font(path, size):
    return ImageFont.truetype(path, size * S)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def sample_stops(stops, t):
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        if t <= t1:
            u = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            return lerp(c0, c1, u)
    return stops[-1][1]


def vertical_gradient(size, stops):
    img = Image.new("RGB", size)
    draw = ImageDraw.Draw(img)
    prev_y = 0
    prev = sample_stops(stops, 0)
    for y in range(1, size[1]):
        color = sample_stops(stops, y / (size[1] - 1))
        if color != prev:
            draw.rectangle((0, prev_y, size[0], y), fill=prev)
            prev = color
            prev_y = y
    draw.rectangle((0, prev_y, size[0], size[1]), fill=prev)
    return img


def radial(size, center, radius, color, peak, power=2.0):
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    steps = 56
    cx, cy = center
    for i in range(steps, 0, -1):
        t = i / steps
        r = radius * t
        alpha = int(peak * (1 - t) ** power)
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color + (alpha,))
    return layer


def round_top_mask(size, radius):
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    w, h = size
    draw.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    if h > radius:
        draw.rectangle((0, radius, w, h), fill=255)
    return mask


def vstrip(size, top, bottom):
    img = Image.new("RGB", size)
    draw = ImageDraw.Draw(img)
    for y in range(size[1]):
        color = lerp(top, bottom, y / max(1, size[1] - 1))
        draw.line([(0, y), (size[0], y)], fill=color)
    return img


def text_size(fnt, text):
    box = fnt.getbbox(text)
    return box[2] - box[0], box[3] - box[1]


def draw_tracked(draw, xy, text, fnt, fill, tracking):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += fnt.getlength(ch) + tracking
    return x


def wallpaper():
    sky = vertical_gradient(
        (SW, SH),
        [
            (0.00, (6, 20, 46)),
            (0.16, (10, 50, 108)),
            (0.38, (21, 102, 176)),
            (0.56, (60, 150, 212)),
            (0.74, (28, 110, 156)),
            (1.00, (11, 69, 92)),
        ],
    ).convert("RGBA")

    light = radial((SW, SH), (int(SW * 0.30), int(SH * 0.36)), int(SW * 0.42), (255, 255, 255), 150, 2.2)
    gold = radial((SW, SH), (int(SW * 0.22), int(SH * 0.62)), int(SW * 0.28), (255, 196, 120), 70, 2.0)
    teal = radial((SW, SH), (int(SW * 0.82), int(SH * 0.92)), int(SW * 0.46), (64, 210, 180), 120, 2.1)
    sky = Image.alpha_composite(sky, light)
    sky = Image.alpha_composite(sky, gold)
    sky = Image.alpha_composite(sky, teal)

    rays = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    ox, oy = int(SW * 0.30), int(SH * 0.34)
    length = int(SW * 0.95)
    import math

    for i in range(16):
        ang = math.radians(-28 + i * 4.6)
        spread = math.radians(0.7)
        p1 = (ox + math.cos(ang - spread) * length, oy + math.sin(ang - spread) * length)
        p2 = (ox + math.cos(ang + spread) * length, oy + math.sin(ang + spread) * length)
        rd.polygon([(ox, oy), p1, p2], fill=(255, 255, 255, 26))
    rays = rays.filter(ImageFilter.GaussianBlur(10 * S))
    sky = Image.alpha_composite(sky, rays)

    vignette = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vignette)
    vd.rectangle((0, 0, SW, int(SH * 0.12)), fill=(4, 12, 32, 70))
    sky = Image.alpha_composite(sky, vignette)

    noise = Image.effect_noise((SW, SH), 8).convert("L")
    noise_rgba = Image.merge("RGBA", (noise, noise, noise, Image.new("L", (SW, SH), 18)))
    sky = Image.alpha_composite(sky, noise_rgba)
    return sky


def draw_pigeon(draw, x, y, s, color):
    draw.ellipse((x, y + s * 0.38, x + s * 0.70, y + s), fill=color)
    draw.ellipse((x + s * 0.48, y + s * 0.02, x + s * 0.92, y + s * 0.50), fill=color)
    draw.polygon(
        [
            (x + s * 0.86, y + s * 0.16),
            (x + s * 1.12, y + s * 0.24),
            (x + s * 0.86, y + s * 0.32),
        ],
        fill=color,
    )
    draw.ellipse((x + s * 0.68, y + s * 0.16, x + s * 0.76, y + s * 0.26), fill=(12, 28, 64))


def window(base, box, title, radius=8):
    x, y, w, h = [v * S for v in box]
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((x + 8 * S, y + 14 * S, x + w + 8 * S, y + h + 16 * S), radius=radius * S, fill=(0, 0, 0, 110))
    shadow = shadow.filter(ImageFilter.GaussianBlur(12 * S))
    base = Image.alpha_composite(base, shadow)

    face = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mask = round_top_mask((w, h), radius * S)
    body = Image.new("RGBA", (w, h), LUNA + (255,))
    bar_h = 34 * S
    bar = vstrip((w, bar_h), (16, 92, 214), (19, 115, 222)).convert("RGBA")
    gloss = Image.new("RGBA", (w, bar_h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gloss)
    gd.rectangle((0, 0, w, int(bar_h * 0.45)), fill=(255, 255, 255, 42))
    bar = Image.alpha_composite(bar, gloss)
    body.paste(bar, (0, 0))
    framed = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    framed.paste(body, (0, 0))
    edge = ImageDraw.Draw(framed)
    edge.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius * S, outline=BLUE_DEEP + (255,), width=max(1, S))
    edge.rectangle((0, h - radius * S, w - 1, h - 1), outline=BLUE_DEEP + (255,))
    face = Image.composite(framed, face, mask)

    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    layer.paste(face, (x, y), face)
    out = Image.alpha_composite(base, layer)

    d = ImageDraw.Draw(out)
    title_font = font(B, 13)
    draw_pigeon(d, x + 12 * S, y + 8 * S, 16 * S, (255, 255, 255, 255))
    d.text((x + 36 * S, y + 8 * S), title, font=title_font, fill=(255, 255, 255, 255))

    bw = 21 * S
    bh = 21 * S
    gap = 3 * S
    by = y + 6 * S
    buttons = [
        (BLUE, "min"),
        (BLUE, "max"),
        ((208, 52, 56), "close"),
    ]
    total = 3 * bw + 2 * gap
    bx = x + w - 8 * S - total
    for color, kind in buttons:
        d.rectangle((bx, by, bx + bw, by + bh), fill=color + (255,), outline=(255, 255, 255, 255))
        if kind == "min":
            d.rectangle((bx + 5 * S, by + 12 * S, bx + bw - 5 * S, by + 14 * S), fill=(255, 255, 255, 255))
        elif kind == "max":
            d.rectangle((bx + 5 * S, by + 5 * S, bx + bw - 5 * S, by + bh - 5 * S), outline=(255, 255, 255, 255), width=S)
        else:
            d.line((bx + 5 * S, by + 5 * S, bx + bw - 5 * S, by + bh - 5 * S), fill=(255, 255, 255, 255), width=S)
            d.line((bx + bw - 5 * S, by + 5 * S, bx + 5 * S, by + bh - 5 * S), fill=(255, 255, 255, 255), width=S)
        bx += bw + gap
    return out


def panel(draw, box, heading, lines):
    x, y, w, h = [v * S for v in box]
    draw.rectangle((x, y, x + w, y + h), fill=PANEL + (255,), outline=LINE + (255,))
    draw.rectangle((x + S, y + S, x + w - S, y + 2 * S), fill=(255, 255, 255, 180))
    hf = font(B, 11)
    draw_tracked(draw, (x + 16 * S, y + 12 * S), heading, hf, BLUE, 1.4 * S)
    lf = font(UI, 16)
    ty = y + 40 * S
    for line in lines:
        draw.text((x + 16 * S, ty), line, font=lf, fill=INK + (255,))
        ty += 28 * S


def desktop_icons(draw):
    labels = ["Projects", "Engine", "GitHub"]
    kinds = ["folder", "window", "term"]
    label_font = font(UI, 12)
    top = 36 * S
    for i, (label, kind) in enumerate(zip(labels, kinds)):
        cx = 58 * S
        cy = top + i * 108 * S
        icon = 36 * S
        ix = cx - icon // 2
        iy = cy
        if kind == "folder":
            draw.rounded_rectangle((ix, iy + 8 * S, ix + icon, iy + icon), radius=2 * S, fill=(240, 196, 74, 255), outline=(176, 124, 20, 255))
            draw.rectangle((ix, iy + 4 * S, ix + 16 * S, iy + 12 * S), fill=(240, 196, 74, 255), outline=(176, 124, 20, 255))
            draw.rectangle((ix + 3 * S, iy + 16 * S, ix + icon - 3 * S, iy + 22 * S), fill=(255, 224, 130, 255))
        elif kind == "window":
            draw.rounded_rectangle((ix, iy, ix + icon, iy + icon), radius=2 * S, fill=LUNA + (255,), outline=BLUE_DEEP + (255,))
            draw.rectangle((ix, iy, ix + icon, iy + 10 * S), fill=BLUE + (255,))
        else:
            draw.rounded_rectangle((ix, iy, ix + icon, iy + icon - 6 * S), radius=2 * S, fill=(12, 22, 40, 255), outline=(170, 210, 255, 255))
            draw.polygon(
                [
                    (ix + 8 * S, iy + icon - 6 * S),
                    (ix + icon // 2, iy + icon + 4 * S),
                    (ix + icon - 8 * S, iy + icon - 6 * S),
                ],
                fill=(12, 22, 40, 255),
            )
            draw.text((ix + 6 * S, iy + 8 * S), ">_", font=font(B, 12), fill=(126, 232, 168, 255))
        tw = label_font.getlength(label)
        tx = cx - tw / 2
        ty = iy + icon + 8 * S
        draw.text((tx + S, ty + S), label, font=label_font, fill=(0, 0, 0, 160))
        draw.text((tx, ty), label, font=label_font, fill=(255, 255, 255, 255))


def taskbar(base):
    h = 46 * S
    y = SH - h
    bar = vstrip((SW, h), (36, 94, 219), (36, 94, 219)).convert("RGBA")
    overlay = Image.new("RGBA", (SW, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rectangle((0, 0, SW, int(h * 0.08)), fill=(44, 98, 227, 255))
    od.rectangle((0, int(h * 0.08), SW, int(h * 0.16)), fill=(44, 98, 227, 255))
    od.line((0, 0, SW, 0), fill=BLUE_DEEP + (255,), width=S)
    bar = Image.alpha_composite(bar, overlay)
    base.paste(bar, (0, y), bar)

    d = ImageDraw.Draw(base)
    sx, sy = 6 * S, y + 5 * S
    sw, sh = 92 * S, 36 * S
    stops = [(0, (60, 139, 39)), (0.49, (38, 176, 28)), (0.51, (27, 139, 14)), (1, (39, 150, 25))]
    for py in range(sh):
        color = sample_stops(stops, py / (sh - 1))
        d.line([(sx, sy + py), (sx + sw, sy + py)], fill=color + (255,))
    d.rectangle((sx, sy, sx + sw, sy + sh), outline=BLUE_DEEP + (255,))
    start_font = font(B, 15)
    label = "start"
    lw = start_font.getlength(label)
    d.text((sx + (sw - lw) / 2, sy + 7 * S), label, font=start_font, fill=(255, 255, 255, 255))

    items = [("Home", True), ("Projects", False), ("Stack", False)]
    ix = sx + sw + 10 * S
    item_font = font(UI, 13)
    for name, pressed in items:
        tw = item_font.getlength(name)
        iw = tw + 28 * S
        ih = 36 * S
        iy = y + 5 * S
        fill = (18, 70, 176, 255) if pressed else (36, 98, 220, 230)
        d.rounded_rectangle((ix, iy, ix + iw, iy + ih), radius=2 * S, fill=fill, outline=(255, 255, 255, 90))
        d.text((ix + 14 * S, iy + 8 * S), name, font=item_font, fill=(255, 255, 255, 255))
        ix += iw + 4 * S

    tray_font = font(UI, 13)
    tray = "elias6969"
    tw = tray_font.getlength(tray)
    d.line((SW - tw - 28 * S, y + 8 * S, SW - tw - 28 * S, y + h - 8 * S), fill=(8, 66, 196, 255), width=S)
    d.text((SW - tw - 16 * S, y + 13 * S), tray, font=tray_font, fill=(255, 255, 255, 255))
    return base


def build_hero():
    img = wallpaper()
    d = ImageDraw.Draw(img)
    desktop_icons(d)
    img = window(img, (148, 36, 1496, 412), "Home")
    d = ImageDraw.Draw(img)

    name_f = font(B, 46)
    sub_f = font(UI, 18)
    loc_f = font(UI, 15)
    d.text((184 * S, 86 * S), "Elias Rezai", font=name_f, fill=INK + (255,))
    d.text((186 * S, 142 * S), "Software developer, full stack and C++ graphics", font=sub_f, fill=(26, 58, 110, 255))
    d.text((186 * S, 172 * S), "Gothenburg   ·   Swedish and English", font=loc_f, fill=MUTED + (255,))

    panels = [
        (184, 210, 448, 164, "WEB", ["React", "TypeScript", "Node.js", "PostgreSQL"]),
        (652, 210, 448, 164, "GRAPHICS", ["C++", "OpenGL", "GLSL", "ImGui"]),
        (1120, 210, 488, 164, "DESK", ["Arch Linux", "Hyprland", "Kitty", "Git"]),
    ]
    for box in panels:
        panel(d, box[:4], box[4], box[5])

    note_f = font(UI, 14)
    note = "I figure out why the code is written that way before I keep it."
    d.text((186 * S, 394 * S), note, font=note_f, fill=MUTED + (255,))

    img = taskbar(img)
    return img.resize((W, H), Image.Resampling.LANCZOS).convert("RGB")


def chip_row(draw, origin, labels, fill, text_color):
    x, y = origin
    fnt = font(SB, 15)
    for label in labels:
        tw = fnt.getlength(label)
        pad_x = 16 * S
        w = tw + pad_x * 2
        h = 36 * S
        draw.rounded_rectangle((x, y, x + w, y + h), radius=4 * S, fill=fill, outline=BLUE_DEEP + (255,))
        draw.text((x + pad_x, y + 7 * S), label, font=fnt, fill=text_color)
        x += w + 10 * S
    return x


def flow_chips(draw, box, labels, fill, text_color):
    x0, y0, max_w = [v * S for v in box]
    fnt = font(SB, 15)
    x, y = x0, y0
    row_h = 36 * S
    gap = 8 * S
    for label in labels:
        tw = fnt.getlength(label)
        w = tw + 32 * S
        if x > x0 and x + w > x0 + max_w:
            x = x0
            y += row_h + gap
        draw.rounded_rectangle((x, y, x + w, y + row_h), radius=3 * S, fill=fill, outline=BLUE_DEEP + (255,))
        draw.text((x + 16 * S, y + 7 * S), label, font=fnt, fill=text_color)
        x += w + gap


def build_stack():
    full = wallpaper()
    band_h = 214
    band = full.crop((0, int(SH * 0.30), SW, int(SH * 0.30) + band_h * S))
    img = window(band, (36, 16, W - 72, band_h - 32), "Stack")
    d = ImageDraw.Draw(img)
    label_f = font(B, 12)
    columns = [
        (72, 500, "GRAPHICS", ["C++", "OpenGL", "GLSL", "ImGui", "CMake"], BLUE + (255,), (255, 255, 255, 255)),
        (590, 620, "WEB", ["C#", ".NET", "TypeScript", "React", "Node.js", "PostgreSQL"], (14, 110, 140, 255), (255, 255, 255, 255)),
        (1230, 400, "ALSO", ["Python", "Java", "Spring", "Bash", "Linux"], LUNA + (255,), INK + (255,)),
    ]
    for x, col_w, label, chips, fill, text_color in columns:
        draw_tracked(d, (x * S, 68 * S), label, label_f, BLUE, 1.4 * S)
        flow_chips(d, (x, 98, col_w), chips, fill, text_color)
    return img.resize((W, band_h), Image.Resampling.LANCZOS).convert("RGB")


if __name__ == "__main__":
    import os

    here = os.path.dirname(os.path.abspath(__file__))
    hero = build_hero()
    hero.save(os.path.join(here, "hero.png"), "PNG", optimize=True)
    stack = build_stack()
    stack.save(os.path.join(here, "stack.png"), "PNG", optimize=True)
    print("wrote", hero.size, stack.size)
