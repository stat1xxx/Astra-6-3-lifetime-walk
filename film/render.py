import numpy as np, cv2, math, subprocess, sys, cairocffi as cairo
W, H, FPS = 1920, 1080, 30
T = 22.0; NF = int(T * FPS)
CY = (0.35, 0.85, 1.0); GRN = (0.35, 1.0, 0.55); WHITE = (1, 1, 1); GOLD = (1, 0.8, 0.3); DIM = (0.55, 0.62, 0.72)
MONO = 'DejaVu Sans Mono'; SANS = 'Inter'
rng = np.random.default_rng(5)

STEPS_DAY = 4961; YEARS = 72; STRIDE = 0.70
STEPS = STEPS_DAY * 365.25 * YEARS; DIST_KM = STEPS * STRIDE / 1000
EARTH_C = 40075.0; MOON_KM = 384400.0; RE = 6371.0
LAPS = DIST_KM / EARTH_C; FRAC = DIST_KM / MOON_KM

from global_land_mask import globe
_la = np.linspace(89.9, -89.9, 512); _lo = np.linspace(-179.9, 179.9, 1024)
LAND = globe.is_land(*np.meshgrid(_la, _lo, indexing='ij'))                  # 512 x 1024, lat 90..-90, lon -180..180
# fibonacci sphere dots
ND = 42000
k = np.arange(ND) + 0.5
phi = np.arccos(1 - 2 * k / ND); theta = math.pi * (1 + 5 ** 0.5) * k
LAT = 90 - np.degrees(phi); LON = (np.degrees(theta) % 360) - 180
li = np.clip(((90 - LAT) / 180 * 511).astype(int), 0, 511); lj = np.clip(((LON + 180) / 360 * 1023).astype(int), 0, 1023)
ISLAND = LAND[li, lj]
P3 = np.stack([np.cos(np.radians(LAT)) * np.cos(np.radians(LON)), np.sin(np.radians(LAT)), np.cos(np.radians(LAT)) * np.sin(np.radians(LON))], 1)
# moon dots with craters
NM = 9000
k2 = np.arange(NM) + 0.5; ph2 = np.arccos(1 - 2 * k2 / NM); th2 = math.pi * (1 + 5 ** 0.5) * k2
M3 = np.stack([np.sin(ph2) * np.cos(th2), np.cos(ph2), np.sin(ph2) * np.sin(th2)], 1)
cr = rng.normal(0, 1, (26, 3)); cr /= np.linalg.norm(cr, axis=1, keepdims=True); crs = rng.uniform(0.08, 0.3, 26)
MOONB = np.ones(NM) * 0.75
for cvec, rad in zip(cr, crs):
    d = np.arccos(np.clip(M3 @ cvec, -1, 1)); MOONB -= 0.45 * np.exp(-(d / rad) ** 2 * 3) - 0.25 * np.exp(-((d - rad) / (rad * 0.25)) ** 2)
MOONB = np.clip(MOONB, 0.2, 1.0)

def ss(a, b, x):
    q = min(1, max(0, (x - a) / (b - a))); return q * q * (3 - 2 * q)

def sphere(buf, pts, bright, cx, cy, R, rot, tilt, dot, light=(0.6, 0.35, 0.72)):
    c, s = math.cos(rot), math.sin(rot)
    x = pts[:, 0] * c - pts[:, 2] * s; z = pts[:, 0] * s + pts[:, 2] * c; y = pts[:, 1]
    ct, st = math.cos(tilt), math.sin(tilt)
    y2 = y * ct - z * st; z2 = y * st + z * ct
    vis = z2 > 0
    L = np.array(light); L /= np.linalg.norm(L)
    shade = np.clip(x * L[0] + y2 * L[1] + z2 * L[2], 0, 1) * 0.85 + 0.15
    X = cx + x * R; Y = cy - y2 * R
    b = bright * shade * (0.35 + 0.65 * z2)          # limb darkening
    m = vis & (X >= 0) & (X < W) & (Y >= 0) & (Y < H)
    np.add.at(buf, (Y[m].astype(int), X[m].astype(int)), b[m])
    return buf

def compose(i):
    t = i / FPS
    # camera: big Earth, then pull back to the true Earth-Moon scale
    z = ss(10.0, 13.0, t)
    R = 330 * (1 - z) + 26 * z
    ecx = 960 * (1 - z) + 190 * z; ecy = 560 * (1 - z) + 790 * z
    moon_x = ecx + 60.34 * R; moon_r = 0.2727 * R
    img = np.zeros((H, W, 3), np.float32); img[:] = (8, 5, 3)
    # stars
    if i == 0 or not hasattr(compose, 'stars'):
        sr = np.random.default_rng(1); n = 900
        compose.stars = (sr.random(n) * W, sr.random(n) * H, sr.random(n) ** 3)
    sx, sy, sb = compose.stars
    st = np.zeros((H, W), np.float32); np.add.at(st, (sy.astype(int), sx.astype(int)), sb * 255)
    img += cv2.GaussianBlur(st, (0, 0), 0.7)[..., None] * np.array([1.0, 0.95, 0.9])
    # earth dots
    buf = np.zeros((H, W), np.float32); land = np.zeros((H, W), np.float32)
    rot = -0.9 + t * 0.12
    sphere(buf, P3[~ISLAND], np.full((~ISLAND).sum(), 0.35), ecx, ecy, R, rot, 0.35, 1)
    sphere(land, P3[ISLAND], np.full(ISLAND.sum(), 1.0), ecx, ecy, R, rot, 0.35, 1)
    sig = max(0.6, R / 330 * 1.1)
    buf = cv2.GaussianBlur(buf, (0, 0), sig); land = cv2.GaussianBlur(land, (0, 0), sig)
    kd = 4.5 / sig ** 2 * min(1.0, (R / 330) ** 2 * (sig / 1.1) ** 2 * 3.0)
    img += buf[..., None] * np.array([255, 120, 40]) * kd * 0.9
    img += land[..., None] * np.array([255, 225, 140]) * kd * 1.2
    # atmosphere rim
    yy, xx = np.ogrid[0:H, 0:W]
    rr = np.sqrt((xx - ecx) ** 2 + (yy - ecy) ** 2) / R
    rim = np.exp(-((rr - 1.0) / 0.035) ** 2) * (rr > 0.97) + np.exp(-((rr - 1.0) / 0.12) ** 2) * 0.35
    img += rim[..., None] * np.array([255, 150, 60]) * 0.55
    # moon
    if moon_x - 40 < W:
        mb = np.zeros((H, W), np.float32)
        sphere(mb, M3, MOONB, moon_x, ecy - 0.0, max(moon_r, 3), t * 0.05, 0.1, 1, light=(-0.4, 0.3, 0.8))
        mb = cv2.GaussianBlur(mb, (0, 0), max(0.5, moon_r / 60))
        img += mb[..., None] * np.array([235, 235, 240]) * (2.5 if moon_r > 20 else 0.5)
        mr = np.sqrt((xx - moon_x) ** 2 + (yy - ecy) ** 2) / max(moon_r, 3)
        img += (np.exp(-((mr - 1) / 0.6) ** 2) * 0.25 * z)[..., None] * np.array([200, 200, 210])
    img = np.clip(img, 0, 255).astype(np.uint8)

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    # ---- the walk ----
    lap_p = LAPS * ss(3.0, 9.6, t)                 # laps walked so far
    age = 1 + 72 * ss(3.0, 9.6, t)
    if t < 10.4:
        a = 1 - ss(9.8, 10.4, t)
        tilt = 0.32
        for L in range(int(math.ceil(lap_p))):
            frac = min(1.0, lap_p - L); rx = R * (1.10 + 0.05 * L); ry = rx * tilt
            ang0 = -math.pi / 2; n = 220; pts = []
            for j in range(int(n * frac) + 1):
                th = ang0 + 2 * math.pi * j / n
                pts.append((ecx + rx * math.cos(th), ecy + ry * math.sin(th) - L * 6, math.sin(th)))
            for j in range(1, len(pts)):
                front = pts[j][2] > 0
                c.set_source_rgba(*GOLD, a * (0.95 if front else 0.35)); c.set_line_width(3.2 if front else 2)
                c.move_to(*pts[j - 1][:2]); c.line_to(*pts[j][:2]); c.stroke()
            if L == int(lap_p) and pts:
                hx, hy, _ = pts[-1]; c.set_source_rgba(1, 1, 1, a); c.arc(hx, hy, 6, 0, 2 * math.pi); c.fill()
    if t >= 12.8:
        # straight line toward the Moon, true scale
        g = ss(13.0, 16.0, t)
        x0 = ecx + R + 4; x1 = ecx + (FRAC * 60.34 + 1) * R * 1.0
        xe = x0 + (x1 - x0) * g
        c.set_source_rgba(*GOLD, 0.95); c.set_line_width(4); c.move_to(x0, ecy); c.line_to(xe, ecy); c.stroke()
        c.set_source_rgba(1, 1, 1, 1); c.arc(xe, ecy, 6, 0, 2 * math.pi); c.fill()
        # remaining distance, dashed
        c.set_source_rgba(*DIM, 0.5); c.set_line_width(1.5); c.set_dash([4, 8]); c.move_to(xe + 10, ecy); c.line_to(moon_x - moon_r - 10, ecy); c.stroke(); c.set_dash([])
        if g > 0.98:
            a = ss(16.0, 16.4, t)
            c.set_source_rgba(*GOLD, a); c.set_line_width(1.5); c.move_to(xe, ecy - 12); c.line_to(xe, ecy - 120); c.stroke()
            c.select_font_face(MONO, 0, 1); c.set_font_size(16); c.set_source_rgba(*DIM, a); c.move_to(xe - 80, ecy - 150); c.show_text('YOUR WHOLE LIFE')
            c.set_font_size(26); c.set_source_rgba(*GOLD, a); c.move_to(xe - 80, ecy - 124); c.show_text(f'{FRAC * 100:.0f}% of the way')
        c.select_font_face(MONO, 0, 1); c.set_font_size(18)
        c.set_source_rgba(*DIM, ss(12.6, 13.2, t)); c.move_to(ecx - 30, ecy + 70); c.show_text('EARTH')
        c.move_to(moon_x - 30, ecy + 70); c.show_text('MOON')
        c.set_font_size(15); c.move_to(moon_x - 70, ecy + 94); c.show_text('384,400 km')
    # ---- HUD ----
    def T_(s, x, y, size, col=WHITE, a=1, font=MONO, bold=False, anchor='l'):
        if a <= 0: return
        c.select_font_face(font, 0, 1 if bold else 0); c.set_font_size(size); e = c.text_extents(s)
        if anchor == 'c': x -= e[4] / 2
        elif anchor == 'r': x -= e[4]
        c.set_source_rgba(*col, a); c.move_to(x, y); c.show_text(s)
    c.set_source_rgba(0.015, 0.025, 0.04, 0.85); c.rectangle(28, 24, W - 56, 90); c.fill()
    c.set_source_rgba(*CY, 0.35); c.set_line_width(1.5); c.rectangle(28.5, 24.5, W - 57, 89); c.stroke()
    T_('ASTRA 6.3', 52, 82, 32, CY, 1, MONO, True)
    T_('LIFETIME WALK  ·  ONE AVERAGE HUMAN', 262, 80, 18, WHITE, 0.75)
    T_('SIMULATING' if t < 16.8 else 'RESULT', W - 52, 78, 16, GOLD, 1, MONO, True, 'r')
    # counters panel
    a = 1 - ss(16.6, 17.0, t)
    if a > 0:
        px0, py0, pw, ph = W - 520, 150, 480, 430
        c.set_source_rgba(0.015, 0.025, 0.04, 0.86 * a); c.rectangle(px0, py0, pw, ph); c.fill()
        c.set_source_rgba(*CY, 0.35 * a); c.rectangle(px0 + 0.5, py0 + 0.5, pw, ph); c.stroke()
        steps = STEPS * ss(3.0, 9.6, t); dist = steps * STRIDE / 1000
        rows = [('AGE', f'{age:4.0f}', WHITE), ('STEPS', f'{steps / 1e6:6.1f} M', WHITE), ('DISTANCE', f'{dist:8,.0f} km', GOLD),
                ('AROUND EARTH', f'{dist / EARTH_C:5.2f} x', CY), ('TO THE MOON', f'{dist / MOON_KM * 100:5.1f} %', GRN)]
        for k_, (l, v, col) in enumerate(rows):
            y = py0 + 64 + k_ * 76
            T_(l, px0 + 26, y, 16, DIM, a, MONO, True); T_(v, px0 + pw - 26, y + 34, 38, col, a, MONO, True, 'r')
        T_(f'{STEPS_DAY:,} steps/day · {STRIDE} m stride', px0 + 26, py0 + ph - 18, 14, DIM, a * 0.9)
    caps = [(0.3, 3.0, 'How far will you walk in your whole life?'), (3.0, 10.0, 'Every step, from your 1st birthday to 73.'),
            (10.0, 16.6, 'Now point it at the Moon.')]
    for a0, b0, s in caps:
        if a0 <= t < b0:
            al = ss(a0, a0 + 0.35, t) * (1 - ss(b0 - 0.35, b0, t)); T_(s, 60, 1010, 40, WHITE, al, SANS, True)
    if t >= 16.8:
        a = ss(16.8, 17.3, t)
        c.set_source_rgba(0.005, 0.01, 0.02, 0.8 * a); c.rectangle(0, 0, W, H); c.fill()
        T_('ASTRA 6.3  ·  RESULT', W / 2, 290, 22, CY, a, MONO, True, 'c')
        T_(f'{FRAC * 100:.0f}% of the way to the Moon.', W / 2, 410, 84, WHITE, a, SANS, True, 'c')
        rows = [('steps in a lifetime', f'{STEPS / 1e6:.0f} million', WHITE), ('distance', f'{DIST_KM:,.0f} km', GOLD), ('around the Earth', f'{LAPS:.1f} times', CY)]
        for k_, (l, v, col) in enumerate(rows):
            aa = a * ss(17.2 + 0.3 * k_, 17.6 + 0.3 * k_, t); y = 520 + k_ * 66
            T_(l, W / 2 - 30, y, 30, DIM, aa, MONO, False, 'r'); T_(v, W / 2 + 10, y, 30, col, aa, MONO, True)
        T_('That\'s a lot of walking. For a quarter of a trip.', W / 2, 830, 36, WHITE, a * ss(18.4, 18.8, t), SANS, True, 'c')
        T_('Steps: Althoff et al., Nature 2017 (4,961/day, smartphone data)', W / 2, 1010, 16, DIM, a * 0.8, MONO, False, 'c')
    surf.flush()
    o = np.ndarray((H, W, 4), np.uint8, surf.get_data()); al = o[..., 3:4].astype(np.uint16)
    out = (img.astype(np.uint16) * (255 - al) // 255 + o[..., :3]).astype(np.uint8)
    sm = cv2.threshold(cv2.resize(o[..., :3], (W // 3, H // 3), interpolation=cv2.INTER_AREA), 120, 255, cv2.THRESH_TOZERO)[1]
    out = cv2.add(out, (cv2.resize(cv2.GaussianBlur(sm, (0, 0), 4), (W, H)) * 0.45).astype(np.uint8))
    return out

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for v in sys.argv[2:]: cv2.imwrite(f'st_{v}.jpg', compose(int(float(v) * FPS)))
    else:
        a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, NF)
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', sys.argv[1]], stdin=subprocess.PIPE)
        for i in range(a, b): enc.stdin.write(compose(i).tobytes())
        enc.stdin.close(); enc.wait()
