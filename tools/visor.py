# Assets for the "visor" theme: an amber targeting display whose corner
# brackets sweep in and lock onto the phyOS logo while data scrolls past.
NAME = "visor"
AMBER = hex_rgb("#ffb020")
PALE = hex_rgb("#fff1d0")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def make(out, logo_path):
    from PIL import ImageFont

    w, h = 1920, 1080
    rgb = radial_gradient(w, h, w / 2, h * 0.45, (16, 18, 22), (2, 3, 4), 1000, 0.85)
    y = np.arange(h)[:, None]
    rgb = rgb + ((y % 4) == 0)[..., None] * np.array(AMBER, np.float32) * 0.025
    dither_save_rgb(rgb, os.path.join(out, "background.png"))

    save(tint_logo(logo_path, 150, PALE, None, 0, 40), os.path.join(out, "logo.png"))
    save(tint_logo(logo_path, 150, AMBER, AMBER, 16, 40), os.path.join(out, "logo-glow.png"))

    # reticle: broken circle, cross ticks and a fine inner scale
    R = 430
    c = canvas(R, R)
    d = ImageDraw.Draw(c)
    m = R * SS // 2
    for a0 in (8, 98, 188, 278):
        arc(d, m, m, 190 * SS, a0, a0 + 74, 3 * SS, AMBER + (220,))
    for i in range(72):
        a = math.radians(i * 5)
        r0 = (172 if i % 9 == 0 else 178) * SS
        r1 = 182 * SS
        d.line((m + math.sin(a) * r0, m - math.cos(a) * r0, m + math.sin(a) * r1, m - math.cos(a) * r1),
               fill=AMBER + (150,), width=2 * SS)
    for a in (0, 90, 180, 270):
        ar = math.radians(a)
        r0, r1 = 196 * SS, 212 * SS
        d.line((m + math.sin(ar) * r0, m - math.cos(ar) * r0, m + math.sin(ar) * r1, m - math.cos(ar) * r1),
               fill=PALE + (255,), width=3 * SS)
    save(finish(glow(c, 4 * SS, 0.9), R, R), os.path.join(out, "reticle.png"))

    # four corner brackets
    B = 64
    for name, sx, sy in (("tl", 1, 1), ("tr", -1, 1), ("bl", 1, -1), ("br", -1, -1)):
        c = canvas(B, B)
        d = ImageDraw.Draw(c)
        x0 = 10 * SS if sx > 0 else (B - 10) * SS
        y0 = 10 * SS if sy > 0 else (B - 10) * SS
        L = 40 * SS
        d.line((x0, y0, x0 + sx * L, y0), fill=AMBER + (255,), width=4 * SS)
        d.line((x0, y0, x0, y0 + sy * L), fill=AMBER + (255,), width=4 * SS)
        d.rectangle((x0 - 3 * SS, y0 - 3 * SS, x0 + 3 * SS, y0 + 3 * SS), fill=PALE + (255,))
        save(finish(glow(c, 4 * SS, 1.2), B, B), os.path.join(out, "bracket-%s.png" % name))

    # a horizontal scan band
    sh = 140
    yy = np.linspace(-1, 1, sh)[:, None]
    band = np.zeros((sh, 1920, 4), np.float32)
    band[..., :3] = AMBER
    band[..., 3] = 26 * np.exp(-(yy / 0.45) ** 2) + 120 * np.exp(-(yy / 0.02) ** 2)
    save(Image.fromarray(np.clip(band, 0, 255).astype(np.uint8)), os.path.join(out, "scan.png"))

    # scrolling readouts for both edges
    font = ImageFont.truetype(MONO, 13 * SS)
    rng = np.random.default_rng(3)
    words = ["SYS", "MEM", "BUS", "NET", "PWR", "IO", "CPU", "DSK", "THM", "SYNC", "CORE", "LINK"]
    states = ["OK", "READY", "ONLINE", "NOMINAL", "LOCK", "PASS"]
    for side in ("left", "right"):
        lines = []
        for _ in range(64):
            kind = rng.integers(0, 4)
            if kind == 0:
                lines.append("0x%08X  %s" % (rng.integers(0, 2 ** 32), rng.choice(words)))
            elif kind == 1:
                lines.append("%-5s %5.1f%%  %s" % (rng.choice(words), rng.uniform(10, 99.9), rng.choice(states)))
            elif kind == 2:
                lines.append(" ".join("%02X" % v for v in rng.integers(0, 256, 6)))
            else:
                lines.append("%s.%02d  %s" % (rng.choice(words), rng.integers(0, 64), rng.choice(states)))
        lh = 22
        tw, th = 300, lh * len(lines)
        c = canvas(tw, th)
        d = ImageDraw.Draw(c)
        for i, line in enumerate(lines):
            a = 150 if rng.random() > 0.15 else 255
            col = PALE if a == 255 else AMBER
            x = 0 if side == "left" else tw * SS - d.textlength(line, font=font)
            d.text((x, i * lh * SS), line, font=font, fill=col + (a,))
        save(finish(c, tw, th), os.path.join(out, "data-%s.png" % side))

    # progress segment
    seg = canvas(14, 8)
    d = ImageDraw.Draw(seg)
    d.rectangle((1 * SS, 1 * SS, 13 * SS, 7 * SS), fill=AMBER + (255,))
    save(finish(seg, 14, 8), os.path.join(out, "segment.png"))

    password_assets(out, AMBER, PALE, (12, 10, 6, 220))


TITLE = "phyOS Visor"
DESCRIPTION = "Amber targeting display locking onto the phyOS logo while data scrolls past"

SCRIPT = r'''
# phyOS "visor" Plymouth theme: an amber targeting display whose corner
# brackets sweep in and lock onto the phyOS logo while data scrolls past.

Window.SetBackgroundTopColor(0.01, 0.012, 0.016);
Window.SetBackgroundBottomColor(0.01, 0.012, 0.016);

W = Window.GetWidth();
H = Window.GetHeight();
X0 = Window.GetX();
Y0 = Window.GetY();
u = Math.Min(W / 1920, H / 1080);
cx = X0 + W / 2;
cy = Y0 + H * 0.45;

tc.red = 1.0; tc.green = 0.95; tc.blue = 0.82;
dim.red = 1.0; dim.green = 0.69; dim.blue = 0.13;

fun scaled(name) {
    local.img = Image(name);
    return img.Scale(img.GetWidth() * u, img.GetHeight() * u);
}

fun centered(img, z) {
    local.s = Sprite(img);
    s.SetPosition(cx - img.GetWidth() / 2, cy - img.GetHeight() / 2, z);
    return s;
}

bg_image = Image("background.png");
bg = Sprite(bg_image.Scale(W, H));
bg.SetPosition(X0, Y0, -100);

reticle_image = scaled("reticle.png");
reticle = centered(reticle_image, 10);
reticle_angle = 0;
logo_glow = centered(scaled("logo-glow.png"), 20);
logo = centered(scaled("logo.png"), 21);

# scrolling readouts at both edges, two copies each so they wrap
data_speed = 0.45 * u;
fun make_column(name, left) {
    local.col.image = scaled(name);
    local.col.h = col.image.GetHeight();
    if (left)
        col.x = X0 + 48 * u;
    else
        col.x = X0 + W - 48 * u - col.image.GetWidth();
    col.a = Sprite(col.image);
    col.b = Sprite(col.image);
    col.a.SetOpacity(0.38);
    col.b.SetOpacity(0.38);
    return col;
}
columns[0] = make_column("data-left.png", 1);
columns[1] = make_column("data-right.png", 0);
columns[1].shift = 0.37;
columns[0].shift = 0;

fun place_columns(t) {
    for (i = 0; i < 2; i++) {
        local.off = t * data_speed + columns[i].shift * columns[i].h;
        off = off - Math.Int(off / columns[i].h) * columns[i].h;
        columns[i].a.SetPosition(columns[i].x, Y0 - off, 1);
        columns[i].b.SetPosition(columns[i].x, Y0 - off + columns[i].h, 1);
    }
}
place_columns(0);

# scan band sweeping down the screen
scan_image = Image("scan.png");
scan_image = scan_image.Scale(W, scan_image.GetHeight() * u);
scan = Sprite(scan_image);
scan.SetZ(5);
SCAN_FRAMES = 260;

# lock-on brackets
brackets[0].image = scaled("bracket-tl.png"); brackets[0].sx = -1; brackets[0].sy = -1;
brackets[1].image = scaled("bracket-tr.png"); brackets[1].sx = 1;  brackets[1].sy = -1;
brackets[2].image = scaled("bracket-bl.png"); brackets[2].sx = -1; brackets[2].sy = 1;
brackets[3].image = scaled("bracket-br.png"); brackets[3].sx = 1;  brackets[3].sy = 1;
bracket_half = brackets[0].image.GetWidth() / 2;
for (i = 0; i < 4; i++) {
    brackets[i].sprite = Sprite(brackets[i].image);
    brackets[i].sprite.SetZ(30);
}
LOCK_X = 128 * u;
LOCK_Y = 118 * u;
FAR_X = 560 * u;
FAR_Y = 330 * u;
CYCLE = 300;

fun ease(t) {
    return 1 - (1 - t) * (1 - t) * (1 - t);
}

fun place_brackets(t) {
    local.p = t - Math.Int(t / CYCLE) * CYCLE;
    local.k = 0;
    local.alpha = 1;
    if (p < 90) {
        k = ease(p / 90);
        alpha = Math.Min(1, p / 30);
    } else if (p < 240) {
        k = 1;
    } else {
        k = 1 - ease((p - 240) / 60) * 0.35;
        alpha = 1 - (p - 240) / 60;
    }
    local.dx = FAR_X + (LOCK_X - FAR_X) * k;
    local.dy = FAR_Y + (LOCK_Y - FAR_Y) * k;
    for (i = 0; i < 4; i++) {
        brackets[i].sprite.SetPosition(cx + brackets[i].sx * dx - bracket_half,
                                       cy + brackets[i].sy * dy - bracket_half, 30);
        brackets[i].sprite.SetOpacity(alpha);
    }
    # the logo flares when the brackets lock
    if (p >= 90 && p < 240)
        logo_glow.SetOpacity(0.6 + 0.4 * Math.Max(0, 1 - (p - 90) / 40));
    else
        logo_glow.SetOpacity(0.35);
}

# segmented progress
SEGMENTS = 24;
seg_image = scaled("segment.png");
seg_step = 18 * u;
bar_y = cy + 300 * u;
seg_x0 = cx - (SEGMENTS * seg_step) / 2;
for (i = 0; i < SEGMENTS; i++) {
    segs[i] = Sprite(seg_image);
    segs[i].SetPosition(seg_x0 + i * seg_step, bar_y, 31);
    segs[i].SetOpacity(0.15);
}
lit = 0;
show_bar = 1;
if (Plymouth.GetMode() != "boot")
    show_bar = 0;

fun set_progress(p) {
    lit = Math.Int(p * SEGMENTS + 0.5);
    for (i = 0; i < SEGMENTS; i++) {
        if (!show_bar)
            segs[i].SetOpacity(0);
        else if (i < lit)
            segs[i].SetOpacity(1);
        else
            segs[i].SetOpacity(0.15);
    }
}
set_progress(0);

prompt_y = bar_y - 20 * u;
msg_y = bar_y + 112 * u;

fun theme_prompt_active(on) {
    if (on)
        show_bar = 0;
    else if (Plymouth.GetMode() == "boot")
        show_bar = 1;
    set_progress(lit / SEGMENTS);
}

fun progress_callback(duration, p) {
    set_progress(p);
}
Plymouth.SetBootProgressFunction(progress_callback);

frame = 0;
fun refresh() {
    frame++;
    place_brackets(frame);
    if (frame % 2)
        return;
    local.s = frame - Math.Int(frame / SCAN_FRAMES) * SCAN_FRAMES;
    scan.SetPosition(X0, Y0 - scan_image.GetHeight() + (H + scan_image.GetHeight()) * s / SCAN_FRAMES, 5);
    place_columns(frame);
    reticle_angle += 0.006;
    reticle.SetImage(reticle_image.Rotate(reticle_angle));
}
Plymouth.SetRefreshFunction(refresh);
'''
