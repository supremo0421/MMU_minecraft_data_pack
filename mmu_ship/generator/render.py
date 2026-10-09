"""Preview renders of a Ship canvas: orthographic views, isometric view, deck plans and sections."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from colors import block_color

FONT = 'C:/Windows/Fonts/malgunbd.ttf' if os.name == 'nt' else '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
FONT_R = 'C:/Windows/Fonts/malgun.ttf' if os.name == 'nt' else '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BG = (24, 28, 36)


def font(size, bold=True):
    return ImageFont.truetype(FONT if bold else FONT_R, size, index=0 if os.name == 'nt' else 1)  # index 1 = KR


def lut(ship):
    n = len(ship.palette)
    top = np.zeros((n, 3)); side = np.zeros((n, 3)); alpha = np.zeros(n)
    for i, s in enumerate(ship.palette):
        if i < 2:
            continue
        t, sd, a = block_color(s)
        top[i] = t; side[i] = sd; alpha[i] = a
        name = s.split('[')[0]
        if any(k in name for k in ('pane', 'bars', 'chain', 'rod', 'button', 'sign', 'carpet', 'torch', 'lantern', 'flower', 'pot', 'trapdoor', 'rail')):
            alpha[i] = min(alpha[i], 0.6)
    return top, side, alpha


def project(ship, axis, reverse, slab=None, shade_depth=True):
    """Orthographic projection along axis (0=x,1=y,2=z). Returns HxWx3 image in (row, col) order."""
    g = ship.grid
    if slab is not None:
        lo, hi = slab
        mask = np.zeros(g.shape, bool)
        sl = [slice(None)] * 3; sl[axis] = slice(lo, hi + 1)
        mask[tuple(sl)] = True
        g = np.where(mask, g, 0)
    top, side, alpha = lut(ship)
    col = top if axis == 1 else side
    n = g.shape[axis]
    order = range(n - 1, -1, -1) if reverse else range(n)
    shape = [s for i, s in enumerate(g.shape) if i != axis]
    acc = np.zeros(shape + [3]); trans = np.ones(shape)
    for k, d in enumerate(order):
        sl = [slice(None)] * 3; sl[axis] = d
        ids = g[tuple(sl)]
        a = alpha[ids]
        if not a.any():
            continue
        c = col[ids]
        if shade_depth:
            c = c * (1.0 - 0.35 * (k / n))
        acc += (trans * a)[..., None] * c
        trans *= (1 - a)
        if trans.max() < 0.02:
            break
    acc += trans[..., None] * np.array(BG)
    return acc


def ortho_views(ship, scale=6):
    L, H, W = ship.L, ship.H, ship.W
    side = project(ship, 2, False)                        # viewer on the port side looking +z: bow to the left
    side = np.transpose(side, (1, 0, 2))[::-1, ::-1]
    starboard = project(ship, 2, True)                    # viewer on the starboard side: bow to the right
    starboard = np.transpose(starboard, (1, 0, 2))[::-1]
    top = project(ship, 1, True)                          # (x, z)
    top = np.transpose(top, (1, 0, 2))                    # rows = z, cols = x
    front = project(ship, 0, True)                        # (y, z), looking from bow toward stern
    front = front[::-1]
    rear = project(ship, 0, False)[::-1, ::-1]
    imgs = [('좌현 측면 (Port)', side), ('우현 측면 (Starboard)', starboard), ('상면 (Top)', top),
            ('정면 (Bow)', front), ('후면 (Stern)', rear)]
    return [(t, Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((a.shape[1] * scale, a.shape[0] * scale), Image.NEAREST)) for t, a in imgs]


def iso(ship, scale=7, theta=35.0, phi=30.0, cut=None):
    """Axonometric voxel render; theta = azimuth from +z toward +x, phi = elevation."""
    g = ship.grid.copy()
    if cut is not None:
        for axis, lo, hi in cut:
            sl = [slice(None)] * 3; sl[axis] = slice(lo, hi)
            g[tuple(sl)] = 0
    top, side, alpha = lut(ship)
    L, H, W = g.shape
    th, ph = math.radians(theta), math.radians(phi)
    st, ct, sp_, cp = math.sin(th), math.cos(th), math.sin(ph), math.cos(ph)
    view = np.array([st * cp, sp_, ct * cp])
    def proj(p):
        x, y, z = p
        u = x * ct - z * st
        v = y * cp - (x * st + z * ct) * sp_
        return u, v
    corners = [proj((x, y, z)) for x in (0, L) for y in (0, H) for z in (0, W)]
    umin = min(c[0] for c in corners); umax = max(c[0] for c in corners)
    vmin = min(c[1] for c in corners); vmax = max(c[1] for c in corners)
    width, height = int((umax - umin) * scale) + 20, int((vmax - vmin) * scale) + 20
    img = Image.new('RGB', (width, height), BG)
    dr = ImageDraw.Draw(img, 'RGBA')
    def sp(x, y, z):
        u, v = proj((x, y, z))
        return (10 + (u - umin) * scale, 10 + (vmax - v) * scale)
    solid = g > 1
    opaque = solid & (alpha[g] >= 0.99)
    faces = []
    normals = [((1, 0, 0), 0.80), ((-1, 0, 0), 0.80), ((0, 0, 1), 0.62), ((0, 0, -1), 0.62), ((0, 1, 0), 1.0)]
    pad = np.zeros((L + 2, H + 2, W + 2), bool); pad[1:-1, 1:-1, 1:-1] = opaque
    xs, ys, zs = np.nonzero(solid)
    depth = xs * view[0] + ys * view[1] + zs * view[2]
    order = np.argsort(depth)
    for i in order:
        x, y, z = int(xs[i]), int(ys[i]), int(zs[i])
        idx = g[x, y, z]
        a = alpha[idx]
        for (n, shade) in normals:
            if np.dot(n, view) <= 0:
                continue
            if pad[x + 1 + n[0], y + 1 + n[1], z + 1 + n[2]]:
                continue
            c = (top[idx] if n[1] == 1 else side[idx]) * shade
            if n == (1, 0, 0):
                pts = [sp(x + 1, y, z), sp(x + 1, y + 1, z), sp(x + 1, y + 1, z + 1), sp(x + 1, y, z + 1)]
            elif n == (-1, 0, 0):
                pts = [sp(x, y, z), sp(x, y + 1, z), sp(x, y + 1, z + 1), sp(x, y, z + 1)]
            elif n == (0, 0, 1):
                pts = [sp(x, y, z + 1), sp(x, y + 1, z + 1), sp(x + 1, y + 1, z + 1), sp(x + 1, y, z + 1)]
            elif n == (0, 0, -1):
                pts = [sp(x, y, z), sp(x, y + 1, z), sp(x + 1, y + 1, z), sp(x + 1, y, z)]
            else:
                pts = [sp(x, y + 1, z), sp(x + 1, y + 1, z), sp(x + 1, y + 1, z + 1), sp(x, y + 1, z + 1)]
            col = tuple(int(v) for v in np.clip(c, 0, 255)) + (int(255 * max(a, 0.3)),)
            dr.polygon(pts, fill=col)
    bb = img.getbbox()
    return img.crop((max(0, bb[0] - 10), max(0, bb[1] - 10), min(width, bb[2] + 10), min(height, bb[3] + 10))) if bb else img


def plan(ship, floor_y, clear, title, scale=11, labels=()):
    """Top-down plan of one deck: shows the first solid block from floor+clear down to the floor."""
    L, H, W = ship.L, ship.H, ship.W
    top, side, alpha = lut(ship)
    img = np.zeros((W, L, 3)) + np.array(BG)
    wall = np.zeros((W, L), bool)
    for x in range(L):
        for z in range(W):
            col = None
            full = 0
            for y in range(floor_y + clear, floor_y - 1, -1):
                i = ship.grid[x, y, z]
                if i > 1:
                    if y >= floor_y + 1:
                        full += 1
                    if col is None:
                        col = top[i] * (0.75 + 0.25 * (y - floor_y) / max(clear, 1))
                        if y == floor_y:
                            col = top[i] * 0.85
            if col is not None:
                img[z, x] = col
            wall[z, x] = full >= clear - 1
    img[wall] = img[wall] * 0.55
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((L * scale, W * scale), Image.NEAREST)
    canvas = Image.new('RGB', (im.width + 40, im.height + 70), BG)
    canvas.paste(im, (20, 50))
    d = ImageDraw.Draw(canvas)
    d.text((20, 10), title, font=font(24), fill=(150, 235, 245))
    f = font(13)
    for (x, z, text) in labels:
        px, pz = 20 + x * scale, 50 + z * scale
        tw = d.textlength(text, font=f)
        d.rounded_rectangle((px - tw / 2 - 4, pz - 10, px + tw / 2 + 4, pz + 10), 4, fill=(10, 12, 18, 200))
        d.text((px - tw / 2, pz - 9), text, font=f, fill=(255, 255, 255))
    return canvas


def section(ship, z_cut, title, scale=8, toward=+1):
    """Side section: looks from z_cut toward +z (toward=+1) through the ship, hiding everything before the cut."""
    g = ship.grid
    W = ship.W
    top, side, alpha = lut(ship)
    rng = range(z_cut, W) if toward > 0 else range(z_cut, -1, -1)
    acc = np.zeros((ship.L, ship.H, 3)); trans = np.ones((ship.L, ship.H))
    for k, z in enumerate(rng):
        ids = g[:, :, z]
        a = alpha[ids]
        c = side[ids] * (1 - 0.5 * min(k, 12) / 12)
        acc += (trans * a)[..., None] * c
        trans *= (1 - a)
    acc += trans[..., None] * np.array(BG)
    img = np.transpose(acc, (1, 0, 2))[::-1]
    if toward < 0:
        img = img[:, ::-1]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((ship.L * scale, ship.H * scale), Image.NEAREST)
    canvas = Image.new('RGB', (im.width + 40, im.height + 60), BG)
    canvas.paste(im, (20, 45))
    ImageDraw.Draw(canvas).text((20, 8), title, font=font(22), fill=(150, 235, 245))
    return canvas


def sheet(parts, title, out):
    """Stacks images vertically with captions."""
    pad = 20
    w = max(im.width for _, im in parts) + 2 * pad
    h = sum(im.height + 40 for _, im in parts) + 80
    canvas = Image.new('RGB', (w, h), BG)
    d = ImageDraw.Draw(canvas)
    d.text((pad, 20), title, font=font(30), fill=(235, 240, 245))
    y = 80
    for cap, im in parts:
        if cap:
            d.text((pad, y), cap, font=font(18), fill=(150, 235, 245))
        canvas.paste(im, (pad, y + 30))
        y += im.height + 40
    canvas.save(out)
    return canvas
