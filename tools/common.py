# Shared drawing helpers for the phyOS Plymouth theme asset generators.
# Assets are drawn at a 1920x1080 reference size; the theme script scales them.
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SS = 3  # supersampling factor for smooth edges


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def canvas(w, h, ss=SS):
    return Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))


def finish(img, w, h):
    return img.resize((w, h), Image.LANCZOS)


def glow(img, radius, strength=1.0):
    """Return img with a soft glow of itself added underneath."""
    blur = img.filter(ImageFilter.GaussianBlur(radius))
    if strength != 1.0:
        a = np.asarray(blur).astype(np.float32)
        a[..., 3] = np.clip(a[..., 3] * strength, 0, 255)
        blur = Image.fromarray(a.astype(np.uint8))
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.alpha_composite(blur)
    out.alpha_composite(img)
    return out


def tint_logo(path, size, rgb, glow_rgb=None, glow_radius=0, pad=0):
    """Load the phyOS logo (white on transparent), tint it and add an optional glow."""
    src = Image.open(path).convert("RGBA")
    src = src.crop(src.getbbox())
    scale = size / max(src.size)
    w, h = round(src.size[0] * scale), round(src.size[1] * scale)
    logo = src.resize((w, h), Image.LANCZOS)
    alpha = np.asarray(logo)[..., 3]
    out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    solid = np.zeros((h, w, 4), np.uint8)
    solid[..., :3] = rgb
    solid[..., 3] = alpha
    solid = Image.fromarray(solid)
    if glow_rgb is not None and glow_radius > 0:
        g = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.uint8)
        g[..., :3] = glow_rgb
        g[pad:pad + h, pad:pad + w, 3] = alpha
        g = Image.fromarray(g).filter(ImageFilter.GaussianBlur(glow_radius))
        out.alpha_composite(g)
        out.alpha_composite(g)
    out.alpha_composite(solid, (pad, pad))
    return out


def radial_gradient(w, h, cx, cy, inner, outer, radius, power=1.0):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / radius
    t = np.clip(d, 0, 1) ** power
    a = np.array(inner, np.float32)
    b = np.array(outer, np.float32)
    rgb = a[None, None, :] * (1 - t[..., None]) + b[None, None, :] * t[..., None]
    return rgb


def dither_save_rgb(rgb, path):
    """Save a float RGB array with light dithering so gradients do not band."""
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]],
                     np.float32) / 16 - 0.47
    h, w = rgb.shape[:2]
    noise = np.tile(bayer, (h // 4 + 1, w // 4 + 1))[:h, :w, None]
    arr = np.clip(np.floor(rgb + 0.5 + noise), 0, 255).astype(np.uint8)
    Image.fromarray(arr, "RGB").save(path, optimize=True)


def save(img, path):
    img.save(path, optimize=True)


def arc(draw, cx, cy, r, a0, a1, width, fill):
    """Arc in degrees, 0 = up, clockwise, on a supersampled canvas."""
    box = (cx - r, cy - r, cx + r, cy + r)
    draw.arc(box, a0 - 90, a1 - 90, fill=fill, width=width)


def password_assets(out, rgb, accent_rgb, fill_rgba=(4, 8, 14, 200)):
    """Entry field and bullet shared by all themes."""
    w, h = 440, 52
    c = canvas(w + 40, h + 40)
    d = ImageDraw.Draw(c)
    o = 20 * SS
    d.rounded_rectangle((o, o, o + w * SS, o + h * SS), radius=8 * SS,
                        fill=fill_rgba, outline=rgb + (230,), width=2 * SS)
    # corner brackets for a HUD look
    L = 14 * SS
    for (x, y, sx, sy) in ((o, o, 1, 1), (o + w * SS, o, -1, 1),
                          (o, o + h * SS, 1, -1), (o + w * SS, o + h * SS, -1, -1)):
        x -= sx * 6 * SS
        y -= sy * 6 * SS
        d.line((x, y, x + sx * L, y), fill=accent_rgb + (255,), width=3 * SS)
        d.line((x, y, x, y + sy * L), fill=accent_rgb + (255,), width=3 * SS)
    c = glow(c, 6 * SS, 0.8)
    save(finish(c, w + 40, h + 40), os.path.join(out, "entry.png"))

    b = canvas(22, 22)
    d = ImageDraw.Draw(b)
    m = 11 * SS
    r = 5 * SS
    d.polygon([(m, m - r), (m + r, m), (m, m + r), (m - r, m)], fill=rgb + (255,))
    b = glow(b, 3 * SS, 1.2)
    save(finish(b, 22, 22), os.path.join(out, "bullet.png"))


def bar_assets(out, rgb, width=560):
    """Progress track and fill (the script scales the fill's width)."""
    t = Image.new("RGBA", (width, 2), rgb + (50,))
    save(t, os.path.join(out, "track.png"))
    c = canvas(width + 24, 26)
    d = ImageDraw.Draw(c)
    d.rectangle((12 * SS, 11 * SS, (12 + width) * SS, 14 * SS), fill=rgb + (255,))
    c = glow(c, 5 * SS, 1.4)
    save(finish(c, width + 24, 26), os.path.join(out, "bar.png"))
