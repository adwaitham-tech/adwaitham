"""Parametric SVG generator for Adwaitham Brand Mark & Brand Logo Blueprint.

Implements Preset B: Balanced Hybrid rotated 180 degrees (point-down),
matching the Adwaitham_Brand Logo reference to exact analytical precision:
  - Outer circumradius: R (vertices at 90, 210, 330 deg in SVG coords)
  - Inner circumradius: r_in = 2R/3  (frame thickness t = R/6)
  - Star tip radius:    r_tip = 4R/9
  - Star waist radius:  r_waist = 2R/15 = 0.30 * r_tip (at 30, 150, 270 deg)
  - Bridge width:       w = R/24 = t/4
  - Ray split:          4 : 2 : 3  (4R/9 star + 2R/9 bridge + 3R/9 frame = R)
  - Single-compound-path vector with opposite subpath winding (CW outer, CCW cutouts)
  - Tagline:            DESIGN • BUILD • EVOLVE
"""

from __future__ import annotations

import math
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent
FONT_STACK = "'Segoe UI', 'Inter', 'Helvetica Neue', Arial, sans-serif"
MONO_STACK = "'Cascadia Mono', 'Consolas', 'Courier New', monospace"


# ---------------------------------------------------------------------------
# 1. Preset B Exact Vector Geometry
# ---------------------------------------------------------------------------

def preset_b_path(
    cx: float,
    cy: float,
    R: float,
    connected: bool = True,
    rotation_deg: float = 0.0,
) -> str:
    """Return a single-compound-path SVG `d` string for Preset B.

    rotation_deg=0 gives the point-down emblem (180° inverted from upright),
    with outer vertices at 90°, 210°, 330° in SVG coords (+x right, +y down).
    rotation_deg=180 gives the prior upright emblem (for blueprint comparison).
    """
    r_in = 2.0 * R / 3.0
    r_tip = 4.0 * R / 9.0
    r_waist = 2.0 * R / 15.0
    hw = R / 48.0  # half of w = R / 24

    def rot(x: float, y: float, deg: float) -> tuple[float, float]:
        # Local frame: ray points straight down (+y). Rotate by (deg - 90 + rotation_deg).
        a = math.radians(deg - 90.0 + rotation_deg)
        ca, sa = math.cos(a), math.sin(a)
        return (cx + x * ca - y * sa, cy + x * sa + y * ca)

    def fmt(p: tuple[float, float]) -> str:
        return f"{p[0]:.3f},{p[1]:.3f}"

    # Outer equilateral triangle (CW in SVG coords: 90 -> 210 -> 330)
    outer = [rot(0.0, R, d) for d in (90.0, 210.0, 330.0)]
    parts = [f"M {fmt(outer[0])} L {fmt(outer[1])} L {fmt(outer[2])} Z"]

    if connected:
        wx = r_waist * math.sqrt(3.0) / 2.0
        wy = r_waist * 0.5
        u = (wx - hw) / wx
        y_shoulder = wy + u * (r_tip - wy)        # ~0.376285 * R
        y_inner_join = r_in - hw * math.sqrt(3.0)  # ~0.630582 * R

        for base_deg in (90.0, 210.0, 330.0):
            # Sector between ray base_deg (right edge +hw, facing base_deg-60°)
            # and adjacent ray base_deg-120° (left edge -hw, also facing base_deg-60°).
            p1 = rot(+hw, y_inner_join, base_deg)
            p2 = rot(+hw, y_shoulder, base_deg)
            p3 = rot(+wx, wy, base_deg)
            p4 = rot(-hw, y_shoulder, base_deg - 120.0)
            p5 = rot(-hw, y_inner_join, base_deg - 120.0)
            # Opposite winding (CCW in SVG coords -> negative shoelace) to outer CW triangle.
            parts.append(
                f"M {fmt(p1)} L {fmt(p5)} L {fmt(p4)} L {fmt(p3)} L {fmt(p2)} Z"
            )
    else:
        # Unconnected micro icon (16 px tier): inner triangle hole (CCW) + floating star (CW)
        inner = [rot(0.0, r_in, d) for d in (90.0, 330.0, 210.0)]
        parts.append(f"M {fmt(inner[0])} L {fmt(inner[1])} L {fmt(inner[2])} Z")
        star = []
        for d in (90.0, 210.0, 330.0):
            star.append(rot(0.0, r_tip, d))
            star.append(rot(0.0, r_waist, d + 60.0))
        parts.append("M " + " L ".join(fmt(p) for p in star) + " Z")

    return " ".join(parts)


def bbox_center_cy(box_cy: float, R: float, inverted: bool = True) -> float:
    """Return triangle centroid y so its outer bounding box centers at box_cy.

    Point-down triangle spans [cy - 0.5*R, cy + 1.0*R], bbox center = cy + 0.25*R.
    So cy = box_cy - 0.25*R puts equal top and bottom padding around the mark!
    """
    return box_cy - 0.25 * R if inverted else box_cy + 0.25 * R


# ---------------------------------------------------------------------------
# 2. Custom Geometric Sans Wordmark: ADWAITHAM (chevron Λ, no crossbar)
# ---------------------------------------------------------------------------

def _fmt_pts(pts: list[tuple[float, float]]) -> str:
    return "M " + " L ".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z"


def _chevron_a(x: float, y: float, h: float = 100.0, s: float = 15.0) -> tuple[str, float]:
    """Chevron 'Λ' with no crossbar, uniform perpendicular stroke width s."""
    w = 96.0
    # Outer apex at (x + w/2, y), outer feet at (x, y+h) and (x+w, y+h)
    half_w = w / 2.0
    diag = math.hypot(half_w, h)
    # Horizontal thickness at baseline corresponding to perpendicular width s
    hs = s * diag / h
    # Inner apex drop along centerline so perpendicular distance to outer edges is s
    dy_in = s * diag / half_w
    pts = [
        (x + half_w, y),
        (x + w, y + h),
        (x + w - hs, y + h),
        (x + half_w, y + dy_in),
        (x + hs, y + h),
        (x, y + h),
    ]
    return _fmt_pts(pts), w


def _letter_d(x: float, y: float, h: float = 100.0, s: float = 15.0) -> tuple[str, float]:
    """Geometric D: vertical stem + straight top/bottom bars + circular right bowl."""
    r_out = h / 2.0
    r_in = r_out - s
    straight = 38.0
    w = straight + r_out
    cx = x + straight
    cy = y + r_out
    d = (
        f"M {x:.2f},{y:.2f} "
        f"L {cx:.2f},{y:.2f} "
        f"A {r_out:.2f},{r_out:.2f} 0 0 1 {cx:.2f},{y + h:.2f} "
        f"L {x:.2f},{y + h:.2f} Z "
        f"M {x + s:.2f},{y + s:.2f} "
        f"L {x + s:.2f},{y + h - s:.2f} "
        f"L {cx:.2f},{y + h - s:.2f} "
        f"A {r_in:.2f},{r_in:.2f} 0 0 0 {cx:.2f},{y + s:.2f} Z"
    )
    return d, w


def _letter_w(x: float, y: float, h: float = 100.0, s: float = 15.0) -> tuple[str, float]:
    """Sharp geometric W with uniform perpendicular diagonal width and full-height center peak."""
    w = 132.0
    qw = w / 4.0  # horizontal span per diagonal leg
    diag = math.hypot(qw, h)
    hs = s * diag / h          # horizontal width along capline / baseline
    dy_in = s * diag / qw      # vertical offset at sharp peaks / valleys
    outer_pts = [
        (x, y),
        (x + hs, y),
        (x + qw + hs * 0.0, y + h - dy_in),
        (x + 2 * qw, y),
        (x + 3 * qw, y + h - dy_in),
        (x + w - hs, y),
        (x + w, y),
        (x + 3 * qw + hs * 0.0, y + h),
        (x + 2 * qw, y + dy_in),
        (x + qw, y + h),
    ]
    # Use crisp offset line intersections for mathematically exact uniform legs
    def line_through(p1: tuple[float, float], p2: tuple[float, float], offset_right: float):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        L = math.hypot(dx, dy)
        # Right-hand normal (nx, ny)
        nx, ny = -dy / L, dx / L
        a = (p1[0] + nx * offset_right, p1[1] + ny * offset_right)
        b = (p2[0] + nx * offset_right, p2[1] + ny * offset_right)
        return a, b

    def intersect(l1, l2) -> tuple[float, float]:
        (x1, y1), (x2, y2) = l1
        (x3, y3), (x4, y4) = l2
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
        py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
        return (px, py)

    # Centerline of W legs (slightly narrower inner stroke so joins never look chunky)
    sw = s * 0.96
    c0 = (x + sw * 0.56, y)
    c1 = (x + qw + sw * 0.14, y + h)
    c2 = (x + 2.0 * qw, y)
    c3 = (x + 3.0 * qw - sw * 0.14, y + h)
    c4 = (x + w - sw * 0.56, y)

    top_l = ((x - 10, y), (x + w + 10, y))
    bot_l = ((x - 10, y + h), (x + w + 10, y + h))
    # Build outer (left/bottom boundary) and inner (right/top boundary)
    l0_o, l0_i = line_through(c0, c1, +sw / 2), line_through(c0, c1, -sw / 2)
    l1_o, l1_i = line_through(c1, c2, +sw / 2), line_through(c1, c2, -sw / 2)
    l2_o, l2_i = line_through(c2, c3, +sw / 2), line_through(c2, c3, -sw / 2)
    l3_o, l3_i = line_through(c3, c4, +sw / 2), line_through(c3, c4, -sw / 2)

    pts = [
        intersect(top_l, l0_o),
        intersect(top_l, l0_i),
        intersect(l0_i, l1_i),
        intersect(l1_i, l2_i),
        intersect(l2_i, l3_i),
        intersect(top_l, l3_i),
        intersect(top_l, l3_o),
        intersect(l3_o, bot_l),
        intersect(l3_o, l2_o),
        intersect(l2_o, l1_o),
        intersect(l1_o, l0_o),
        intersect(l0_o, bot_l),
    ]
    # Note: let outer feet be flat-cut cleanly at y + h (matches reference sheet!)
    p_bl1 = intersect(l0_o, bot_l)
    p_bl2 = intersect(l1_o, bot_l)
    p_br1 = intersect(l2_o, bot_l)
    p_br2 = intersect(l3_o, bot_l)
    p_tl_m1 = intersect(top_l, l1_i)
    p_tl_m2 = intersect(top_l, l2_i)
    # Use clean horizontal flat caps on bottom valleys & center peak so they align strictly to baseline/capline
    _ = outer_pts
    clean_pts = [
        intersect(top_l, l0_o),
        intersect(top_l, l0_i),
        intersect(l0_i, l1_i),
        p_tl_m1,
        p_tl_m2,
        intersect(l2_i, l3_i),
        intersect(top_l, l3_i),
        intersect(top_l, l3_o),
        p_br2,
        p_br1,
        intersect(l2_o, l1_o),
        p_bl2,
        p_bl1,
    ]
    # Shift so left edge starts exactly at x
    min_x = min(p[0] for p in clean_pts)
    max_x = max(p[0] for p in clean_pts)
    dx = x - min_x
    shifted = [(px + dx, py) for px, py in clean_pts]
    return _fmt_pts(shifted), (max_x - min_x)


def _letter_i(x: float, y: float, h: float = 100.0, s: float = 15.0) -> tuple[str, float]:
    pts = [(x, y), (x + s, y), (x + s, y + h), (x, y + h)]
    return _fmt_pts(pts), s


def _letter_t(x: float, y: float, h: float = 100.0, s: float = 15.0) -> tuple[str, float]:
    w = 88.0
    cx = x + w / 2.0
    pts = [
        (x, y),
        (x + w, y),
        (x + w, y + s),
        (cx + s / 2.0, y + s),
        (cx + s / 2.0, y + h),
        (cx - s / 2.0, y + h),
        (cx - s / 2.0, y + s),
        (x, y + s),
    ]
    return _fmt_pts(pts), w


def _letter_h(x: float, y: float, h: float = 100.0, s: float = 15.0) -> tuple[str, float]:
    w = 88.0
    ym = y + (h - s) / 2.0
    pts = [
        (x, y),
        (x + s, y),
        (x + s, ym),
        (x + w - s, ym),
        (x + w - s, y),
        (x + w, y),
        (x + w, y + h),
        (x + w - s, y + h),
        (x + w - s, ym + s),
        (x + s, ym + s),
        (x + s, y + h),
        (x, y + h),
    ]
    return _fmt_pts(pts), w


def _letter_m(x: float, y: float, h: float = 100.0, s: float = 15.0) -> tuple[str, float]:
    """Geometric M with vertical outer stems and sharp center V reaching baseline."""
    w = 106.0
    # Wait: match reference image's sleek M! In media_1798867482940_f8fbc2e8.jpg,
    # M is actually chevron-style with slanted outer legs OR vertical stems!
    # Looking closely at the attached image: outer legs are vertical slightly? No —
    # wait, look at ADWAITHAM: M has slanted outer legs! Actually it's an exact
    # upside-down W (same crisp geometric diagonal M: /\/\/ silhouette — angled
    # outer legs spreading slightly outward toward the baseline, sharp top peaks)!
    # Let's build the exact crisp angled M matching the reference sheet's M!
    def line_through(p1: tuple[float, float], p2: tuple[float, float], offset_right: float):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        return ((p1[0] + nx * offset_right, p1[1] + ny * offset_right),
                (p2[0] + nx * offset_right, p2[1] + ny * offset_right))

    def intersect(l1, l2) -> tuple[float, float]:
        (x1, y1), (x2, y2) = l1
        (x3, y3), (x4, y4) = l2
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
        py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
        return (px, py)

    sw = s * 0.96
    qw = w / 4.0
    c0 = (x + sw * 0.52, y + h)
    c1 = (x + qw + sw * 0.08, y)
    c2 = (x + 2.0 * qw, y + h)
    c3 = (x + 3.0 * qw - sw * 0.08, y)
    c4 = (x + w - sw * 0.52, y + h)

    top_l = ((x - 10, y), (x + w + 10, y))
    bot_l = ((x - 10, y + h), (x + w + 10, y + h))
    # Normals flip sign going upward first, so offset left = outer top, offset right = inner
    l0_o, l0_i = line_through(c0, c1, -sw / 2), line_through(c0, c1, +sw / 2)
    l1_o, l1_i = line_through(c1, c2, -sw / 2), line_through(c1, c2, +sw / 2)
    l2_o, l2_i = line_through(c2, c3, -sw / 2), line_through(c2, c3, +sw / 2)
    l3_o, l3_i = line_through(c3, c4, -sw / 2), line_through(c3, c4, +sw / 2)

    pts = [
        intersect(bot_l, l0_o),
        intersect(top_l, l0_o),
        intersect(top_l, l1_o),
        intersect(l1_o, l2_o),
        intersect(top_l, l2_o),
        intersect(top_l, l3_o),
        intersect(bot_l, l3_o),
        intersect(bot_l, l3_i),
        intersect(l3_i, l2_i),
        intersect(bot_l, l2_i),
        intersect(bot_l, l1_i),
        intersect(l1_i, l0_i),
        intersect(bot_l, l0_i),
    ]
    min_x = min(p[0] for p in pts)
    max_x = max(p[0] for p in pts)
    dx = x - min_x
    shifted = [(px + dx, py) for px, py in pts]
    return _fmt_pts(shifted), (max_x - min_x)


def adwaitham_wordmark(x: float, y: float, height: float = 100.0, fill: str = "#000000") -> tuple[str, float]:
    """Build exact vector SVG <path> group for ADWAITHAM at (x, y), cap-height=height."""
    scale = height / 100.0
    s = 15.0 * scale
    glyphs = [
        ("A", _chevron_a),
        ("D", _letter_d),
        ("W", _letter_w),
        ("A", _chevron_a),
        ("I", _letter_i),
        ("T", _letter_t),
        ("H", _letter_h),
        ("A", _chevron_a),
        ("M", _letter_m),
    ]
    # Optically tuned kerning pairs (at height=100)
    kern_after = {
        ("A", "D"): 18.0,
        ("D", "W"): 15.0,
        ("W", "A"): 10.0,
        ("A", "I"): 18.0,
        ("I", "T"): 14.0,
        ("T", "H"): 17.0,
        ("H", "A"): 15.0,
        ("A", "M"): 10.0,
    }
    paths = []
    cur = 0.0
    for idx, (ch, fn) in enumerate(glyphs):
        d, adv = fn(cur, 0.0, 100.0, 15.0)
        paths.append(f'<path d="{d}" fill="{fill}" fill-rule="evenodd"/>')
        cur += adv
        if idx + 1 < len(glyphs):
            cur += kern_after[(ch, glyphs[idx + 1][0])]
    _ = s
    total_w = cur * scale
    svg = f'<g transform="translate({x:.2f},{y:.2f}) scale({scale:.5f})">' + "".join(paths) + "</g>"
    return svg, total_w


def tagline_svg(
    cx: float,
    baseline_y: float,
    font_size: float = 31.0,
    letter_spacing: float = 10.5,
    dot_gap: float = 36.0,
    fill: str = "#111827",
    weight: int = 400,
) -> str:
    """Render widely tracked 'DESIGN • BUILD • EVOLVE' centered horizontally at cx."""
    # Exact vector spacing with true circular middots for balanced alignment
    words = ["DESIGN", "BUILD", "EVOLVE"]
    # Estimate word widths conservatively using character advance factor (~0.64 + letter_spacing)
    est_widths = [len(w) * (font_size * 0.63 + letter_spacing) - letter_spacing for w in words]
    dot_r = font_size * 0.14
    total_w = sum(est_widths) + 2 * (2 * dot_gap + 2 * dot_r)
    cur_x = cx - total_w / 2.0
    dot_cy = baseline_y - font_size * 0.34
    elems = []
    for i, (word, ww) in enumerate(zip(words, est_widths)):
        elems.append(
            f'<text x="{cur_x + ww / 2.0:.2f}" y="{baseline_y:.2f}" '
            f'text-anchor="middle" font-family="{FONT_STACK}" font-size="{font_size:.1f}" '
            f'font-weight="{weight}" letter-spacing="{letter_spacing:.1f}" fill="{fill}">{word}</text>'
        )
        cur_x += ww
        if i < len(words) - 1:
            cur_x += dot_gap + dot_r
            elems.append(f'<circle cx="{cur_x:.2f}" cy="{dot_cy:.2f}" r="{dot_r:.2f}" fill="{fill}"/>')
            cur_x += dot_r + dot_gap
    return "".join(elems)


def _svg_wrap(width: int, height: int, body: str, defs: str = "", bg: str | None = None) -> str:
    bg_rect = f'<rect x="0" y="0" width="{width}" height="{height}" fill="{bg}"/>\n' if bg else ""
    defs_block = f"<defs>\n{defs}\n</defs>\n" if defs else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">\n'
        f"{defs_block}{bg_rect}{body}\n</svg>\n"
    )


# ---------------------------------------------------------------------------
# 3. Standalone Vector Exports
# ---------------------------------------------------------------------------

def build_standalone_mark(fill: str, connected: bool = True, size: int = 512) -> str:
    R = size * 0.44
    cx = size / 2.0
    cy = bbox_center_cy(size / 2.0, R, inverted=True)
    d = preset_b_path(cx, cy, R, connected=connected)
    return _svg_wrap(
        size,
        size,
        f'  <path d="{d}" fill="{fill}" fill-rule="nonzero"/>',
    )


def build_horizontal_lockup(fill: str = "#000000", tagline_fill: str = "#111827") -> str:
    W, H = 1580, 420
    R = 198.0
    mark_cx = 232.0
    mark_cy = bbox_center_cy(H / 2.0, R, inverted=True)
    mark_d = preset_b_path(mark_cx, mark_cy, R, connected=True)
    wm_svg, wm_w = adwaitham_wordmark(514.0, 128.0, height=104.0, fill=fill)
    wm_cx = 514.0 + wm_w / 2.0
    body = (
        f'  <path d="{mark_d}" fill="{fill}" fill-rule="nonzero"/>\n'
        f'  <rect x="448" y="84" width="4" height="252" fill="{fill}"/>\n'
        f"  {wm_svg}\n"
        f'  {tagline_svg(wm_cx, 304.0, font_size=31.0, letter_spacing=11.0, dot_gap=44.0, fill=tagline_fill, weight=400)}'
    )
    return _svg_wrap(W, H, body)


# ---------------------------------------------------------------------------
# 4. Master Brand Mark Sheet (2400 × 1656 px)
# ---------------------------------------------------------------------------

def build_brand_mark_sheet() -> str:
    W, H = 2400, 1656
    defs = """  <linearGradient id="app-icon-grad" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#6B21A8"/>
    <stop offset="48%" stop-color="#3730A3"/>
    <stop offset="100%" stop-color="#0284C7"/>
  </linearGradient>"""

    parts: list[str] = []

    # Header
    parts.append(
        f'<text x="96" y="88" font-family="{FONT_STACK}" font-size="42" font-weight="500" '
        f'letter-spacing="-0.4" fill="#0F172A">ADWAITHAM — Brand Mark (Preset B: Balanced Hybrid)</text>'
    )
    parts.append(
        f'<text x="96" y="128" font-family="{FONT_STACK}" font-size="19.5" font-weight="400" '
        f'fill="#334155">Ray Split 4 : 2 : 3   •   t = R/6   •   r_in = 2R/3   •   r_tip = 4R/9   •   '
        f'r_waist = 2R/15 (0.30 × r_tip)   •   w = R/24 (t/4)   •   Single-Compound-Path Vector</text>'
    )
    parts.append('<line x1="96" y1="148" x2="2304" y2="148" stroke="#CBD5E1" stroke-width="1.5"/>')

    # --- Section 1: Primary Horizontal Lockup & Standalone Emblem ---
    parts.append(
        f'<text x="96" y="180" font-family="{FONT_STACK}" font-size="16" font-weight="500" '
        f'letter-spacing="0.6" fill="#475569">PRIMARY HORIZONTAL LOCKUP</text>'
    )
    parts.append(
        '<rect x="96" y="200" width="1716" height="444" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5"/>'
    )
    lock_R = 204.0
    lock_cx = 368.0
    lock_cy = bbox_center_cy(422.0, lock_R, inverted=True)
    parts.append(f'<path d="{preset_b_path(lock_cx, lock_cy, lock_R)}" fill="#000000" fill-rule="nonzero"/>')
    parts.append('<rect x="594" y="294" width="4" height="256" fill="#000000"/>')
    wm_svg, wm_w = adwaitham_wordmark(658.0, 322.0, height=110.0, fill="#000000")
    parts.append(wm_svg)
    wm_cx = 658.0 + wm_w / 2.0
    parts.append(
        tagline_svg(wm_cx, 506.0, font_size=31.0, letter_spacing=12.5, dot_gap=52.0, fill="#111827", weight=400)
    )

    parts.append(
        f'<text x="1860" y="180" font-family="{FONT_STACK}" font-size="16" font-weight="500" '
        f'letter-spacing="0.6" fill="#475569">STANDALONE EMBLEM</text>'
    )
    parts.append(
        '<rect x="1860" y="200" width="444" height="444" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5"/>'
    )
    solo_R = 212.0
    solo_cy = bbox_center_cy(422.0, solo_R, inverted=True)
    parts.append(f'<path d="{preset_b_path(2082.0, solo_cy, solo_R)}" fill="#000000" fill-rule="nonzero"/>')

    # --- Section 2: Official Colorways & App Icon ---
    parts.append(
        f'<text x="96" y="724" font-family="{FONT_STACK}" font-size="16" font-weight="500" '
        f'letter-spacing="0.6" fill="#475569">OFFICIAL COLORWAYS &amp; APP ICON</text>'
    )
    tile_sz = 412
    tile_gap = 37
    tile_y = 744
    colorways = [
        ("Inverted Mono", "#FFFFFF on #000000", "#000000", "#FFFFFF", False),
        ("Electric Cyan / Navy", "#00A0FE on #0B1027", "#0B1027", "#00A0FE", False),
        ("Amber Orange / Charcoal", "#FE7900 on #191513", "#191513", "#FE7900", False),
        ("Mint Teal / Deep Teal", "#00E0B6 on #041316", "#041316", "#00E0B6", False),
        ("Gradient App Icon", "#6B21A8 → #3730A3 → #0284C7", "url(#app-icon-grad)", "#FFFFFF", True),
    ]
    for i, (label, hex_desc, bg, fg, is_app_icon) in enumerate(colorways):
        tx = 96 + i * (tile_sz + tile_gap)
        tcx = tx + tile_sz / 2.0
        tcy = tile_y + tile_sz / 2.0
        if is_app_icon:
            parts.append(
                f'<rect x="{tx}" y="{tile_y}" width="{tile_sz}" height="{tile_sz}" '
                f'fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5"/>'
            )
            pad = 12
            parts.append(
                f'<rect x="{tx + pad}" y="{tile_y + pad}" width="{tile_sz - 2 * pad}" '
                f'height="{tile_sz - 2 * pad}" rx="90" ry="90" fill="{bg}"/>'
            )
            r = 152.0
        else:
            parts.append(
                f'<rect x="{tx}" y="{tile_y}" width="{tile_sz}" height="{tile_sz}" fill="{bg}"/>'
            )
            r = 200.0
        cy = bbox_center_cy(tcy, r, inverted=True)
        parts.append(f'<path d="{preset_b_path(tcx, cy, r)}" fill="{fg}" fill-rule="nonzero"/>')
        parts.append(
            f'<text x="{tcx:.1f}" y="{tile_y + tile_sz + 40}" text-anchor="middle" '
            f'font-family="{FONT_STACK}" font-size="16" font-weight="500" fill="#1E293B">{label}</text>'
        )
        parts.append(
            f'<text x="{tcx:.1f}" y="{tile_y + tile_sz + 61}" text-anchor="middle" '
            f'font-family="{FONT_STACK}" font-size="14.5" font-weight="400" fill="#475569">{hex_desc}</text>'
        )

    # --- Section 3: Small-Scale Legibility Test ---
    parts.append(
        f'<text x="96" y="1266" font-family="{FONT_STACK}" font-size="16" font-weight="500" '
        f'letter-spacing="0.6" fill="#475569">SMALL-SCALE LEGIBILITY TEST  (128 px → 16 px Proportional Preview)</text>'
    )
    parts.append(
        '<rect x="96" y="1286" width="2208" height="292" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5"/>'
    )
    # Exact proportional previews matching w = R/24 = 0.02 * S => R = 0.48 * S
    scale_items = [
        (128, 224, True),
        (64, 520, True),
        (48, 760, True),
        (32, 996, True),
        (24, 1218, True),
        (16, 1432, False),  # 16 px unconnected icon per Scale Guide
    ]
    preview_cy = 1412.0
    for s_px, cx_pos, conn in scale_items:
        bx = cx_pos - s_px / 2.0
        by = preview_cy - s_px / 2.0
        parts.append(
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{s_px}" height="{s_px}" '
            f'fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.2"/>'
        )
        r = 0.48 * s_px
        cy_tri = bbox_center_cy(preview_cy, r, inverted=True)
        parts.append(
            f'<path d="{preset_b_path(cx_pos, cy_tri, r, connected=conn)}" fill="#000000" fill-rule="nonzero"/>'
        )
        parts.append(
            f'<text x="{cx_pos}" y="1518" text-anchor="middle" '
            f'font-family="{FONT_STACK}" font-size="15" font-weight="500" fill="#1E293B">{s_px} px</text>'
        )
        parts.append(
            f'<text x="{cx_pos}" y="1538" text-anchor="middle" '
            f'font-family="{FONT_STACK}" font-size="14" font-weight="400" fill="#475569">'
            f'(w ≈ {s_px * 0.02:.2f} px)</text>'
        )

    # Brand Identity & Scale Guide box
    gx, gy, gw, gh = 1694, 1364, 540, 146
    parts.append(
        f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="12" ry="12" '
        f'fill="#F1F5F9" stroke="#CBD5E1" stroke-width="1.5"/>'
    )
    gcx = gx + gw / 2.0
    guide_lines = [
        ("Brand Identity &amp; Scale Guide", 500, "#0F172A", 16.0),
        ("• Wordmark: Custom geometric sans (chevron Λ, no crossbar)", 400, "#334155", 14.5),
        ("• Tagline: DESIGN • BUILD • EVOLVE (widely tracked light)", 400, "#334155", 14.5),
        ("• ≥ 48 px: Full connected Preset B mark", 400, "#334155", 14.5),
        ("• 24–32 px: Light bridge hold  |  16 px: Unconnected icon", 400, "#334155", 14.5),
    ]
    for idx, (txt, wt, col, fs) in enumerate(guide_lines):
        ly = gy + 30 + idx * 25.5
        parts.append(
            f'<text x="{gcx:.1f}" y="{ly:.1f}" text-anchor="middle" '
            f'font-family="{FONT_STACK}" font-size="{fs}" font-weight="{wt}" fill="{col}">{txt}</text>'
        )

    # Footer
    parts.append(
        f'<text x="1200" y="1620" text-anchor="middle" font-family="{FONT_STACK}" font-size="16" '
        f'font-weight="400" fill="#64748B">'
        f'ADWAITHAM  •  DESIGN • BUILD • EVOLVE  •  Finalized Master Brand Mark Sheet (2400 × 1656 px)</text>'
    )

    return _svg_wrap(W, H, "\n".join(parts), defs=defs, bg="#FFFFFF")


# ---------------------------------------------------------------------------
# 5. Brand Logo Blueprint Sheet (2400 × 1656 px)
# ---------------------------------------------------------------------------

def _dim_line(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    label: str,
    color: str = "#0284C7",
    label_dx: float = 0.0,
    label_dy: float = -8.0,
    anchor: str = "middle",
    font_size: float = 15.0,
    ticks: bool = True,
) -> str:
    """Clean architectural dimension line with perpendicular end ticks and text."""
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    if L == 0:
        return ""
    nx, ny = -dy / L * 7.0, dx / L * 7.0
    t_str = ""
    if ticks:
        t_str = (
            f'<line x1="{x1 - nx:.2f}" y1="{y1 - ny:.2f}" x2="{x1 + nx:.2f}" y2="{y1 + ny:.2f}" stroke="{color}" stroke-width="1.5"/>'
            f'<line x1="{x2 - nx:.2f}" y1="{y2 - ny:.2f}" x2="{x2 + nx:.2f}" y2="{y2 + ny:.2f}" stroke="{color}" stroke-width="1.5"/>'
        )
    mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
    return (
        f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{color}" stroke-width="1.5"/>'
        f"{t_str}"
        f'<text x="{mx + label_dx:.2f}" y="{my + label_dy:.2f}" text-anchor="{anchor}" '
        f'font-family="{MONO_STACK}" font-size="{font_size:.1f}" font-weight="600" fill="{color}">{label}</text>'
    )


def build_brand_logo_blueprint() -> str:
    W, H = 2400, 1656
    defs = """  <pattern id="bp-grid-minor" width="24" height="24" patternUnits="userSpaceOnUse">
    <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#E2E8F0" stroke-width="0.75"/>
  </pattern>
  <pattern id="bp-grid-major" width="96" height="96" patternUnits="userSpaceOnUse">
    <rect width="96" height="96" fill="url(#bp-grid-minor)"/>
    <path d="M 96 0 L 0 0 0 96" fill="none" stroke="#CBD5E1" stroke-width="1.1"/>
  </pattern>
  <linearGradient id="bp-app-grad" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#6B21A8"/>
    <stop offset="48%" stop-color="#3730A3"/>
    <stop offset="100%" stop-color="#0284C7"/>
  </linearGradient>
  <clipPath id="bp-zoom-clip">
    <rect x="1378" y="232" width="540" height="414"/>
  </clipPath>"""

    parts: list[str] = []

    # Header
    parts.append(
        f'<text x="96" y="88" font-family="{FONT_STACK}" font-size="42" font-weight="500" '
        f'letter-spacing="-0.4" fill="#0F172A">ADWAITHAM — Brand Logo Blueprint (Preset B: 180° Inverted)</text>'
    )
    parts.append(
        f'<text x="96" y="128" font-family="{FONT_STACK}" font-size="19.5" font-weight="400" '
        f'fill="#334155">Point-Down Orientation (90° Apex)   •   Ray Split 4 : 2 : 3   •   t = R/6   •   '
        f'w = R/24 (t/4)   •   Tagline: DESIGN • BUILD • EVOLVE</text>'
    )
    parts.append('<line x1="96" y1="148" x2="2304" y2="148" stroke="#CBD5E1" stroke-width="1.5"/>')

    # =======================================================================
    # Panel 01: Master Construction Grid & Radial Geometry (Left)
    # =======================================================================
    p1x, p1y, p1w, p1h = 96, 184, 1226, 1002
    parts.append(
        f'<text x="{p1x}" y="176" font-family="{FONT_STACK}" font-size="15.5" font-weight="600" '
        f'letter-spacing="0.8" fill="#475569">01 / MASTER CONSTRUCTION GRID &amp; RADIAL GEOMETRY (POINT-DOWN 180°)</text>'
    )
    parts.append(
        f'<rect x="{p1x}" y="{p1y}" width="{p1w}" height="{p1h}" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5"/>'
    )
    parts.append(
        f'<rect x="{p1x + 1}" y="{p1y + 1}" width="{p1w - 2}" height="{p1h - 2}" fill="url(#bp-grid-major)" opacity="0.65"/>'
    )

    R = 304.0
    cx = 668.0
    cy = 606.0  # circle y: [302, 910], tri y: [454, 910] — ample room above & below!
    r_in = 2.0 * R / 3.0
    r_tip = 4.0 * R / 9.0
    r_waist = 2.0 * R / 15.0

    # Concentric reference circles
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{R:.2f}" fill="none" stroke="#0284C7" stroke-width="1.3" opacity="0.72"/>')
    parts.append(
        f'<circle cx="{cx}" cy="{cy}" r="{r_in:.2f}" fill="none" stroke="#0284C7" stroke-width="1.2" '
        f'stroke-dasharray="7 5" opacity="0.65"/>'
    )
    parts.append(
        f'<circle cx="{cx}" cy="{cy}" r="{r_tip:.2f}" fill="none" stroke="#0EA5E9" stroke-width="1.1" '
        f'stroke-dasharray="5 5" opacity="0.75"/>'
    )
    parts.append(
        f'<circle cx="{cx}" cy="{cy}" r="{r_waist:.2f}" fill="none" stroke="#4F46E5" stroke-width="1.2" '
        f'stroke-dasharray="4 4" opacity="0.8"/>'
    )

    # Radial axes (90, 210, 330) and bisectors (30, 150, 270)
    for deg, lbl, dx_l, dy_l, anc in [
        (90, "90° (Apex)", 0, 24, "middle"),
        (210, "210°", -14, -8, "end"),
        (330, "330°", 14, -8, "start"),
    ]:
        a = math.radians(deg)
        ex, ey = cx + (R + 30) * math.cos(a), cy + (R + 30) * math.sin(a)
        parts.append(
            f'<line x1="{cx}" y1="{cy}" x2="{ex:.2f}" y2="{ey:.2f}" stroke="#0284C7" stroke-width="1.1" opacity="0.72"/>'
        )
        parts.append(
            f'<text x="{ex + dx_l:.2f}" y="{ey + dy_l:.2f}" text-anchor="{anc}" '
            f'font-family="{MONO_STACK}" font-size="14" font-weight="600" fill="#0369A1">{lbl}</text>'
        )
    for deg, lbl, dx_l, dy_l, anc in [
        (30, "30° (Waist)", 12, 10, "start"),
        (150, "150°", -12, 10, "end"),
        (270, "270° (Waist Axis)", 0, -14, "middle"),
    ]:
        a = math.radians(deg)
        ex, ey = cx + (R + 26) * math.cos(a), cy + (R + 26) * math.sin(a)
        parts.append(
            f'<line x1="{cx}" y1="{cy}" x2="{ex:.2f}" y2="{ey:.2f}" stroke="#4F46E5" stroke-width="1.0" '
            f'stroke-dasharray="5 5" opacity="0.58"/>'
        )
        parts.append(
            f'<text x="{ex + dx_l:.2f}" y="{ey + dy_l:.2f}" text-anchor="{anc}" '
            f'font-family="{MONO_STACK}" font-size="13.5" font-weight="600" fill="#4338CA">{lbl}</text>'
        )

    # Mark overlay (translucent slate fill + crisp outline)
    d_main = preset_b_path(cx, cy, R, connected=True)
    parts.append(f'<path d="{d_main}" fill="#0F172A" fill-opacity="0.14" stroke="#0F172A" stroke-width="2.6" fill-rule="nonzero"/>')

    # Outer vertices & centroid markers
    for deg in (90, 210, 330):
        a = math.radians(deg)
        vx, vy = cx + R * math.cos(a), cy + R * math.sin(a)
        parts.append(f'<circle cx="{vx:.2f}" cy="{vy:.2f}" r="4.5" fill="#0284C7"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="#4F46E5"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="9" fill="none" stroke="#4F46E5" stroke-width="1.3"/>')

    # Key dimension bars around emblem (non-overlapping pill labels)
    top_y = cy - R * 0.5
    bot_y = cy + R
    half_w = R * math.sqrt(3.0) / 2.0
    parts.append(f'<rect x="{cx - 106}" y="382" width="212" height="24" rx="4" fill="#FFFFFF" fill-opacity="0.92"/>')
    parts.append(
        _dim_line(cx - half_w, 412, cx + half_w, 412, "W = √3 · R  ≈  1.732 R", color="#0F172A", label_dy=-11)
    )
    parts.append(f'<line x1="{cx - half_w:.2f}" y1="412" x2="{cx - half_w:.2f}" y2="{top_y:.2f}" stroke="#94A3B8" stroke-width="1" stroke-dasharray="3 3"/>')
    parts.append(f'<line x1="{cx + half_w:.2f}" y1="412" x2="{cx + half_w:.2f}" y2="{top_y:.2f}" stroke="#94A3B8" stroke-width="1" stroke-dasharray="3 3"/>')

    parts.append(f'<rect x="136" y="{(top_y + bot_y)/2 - 14:.1f}" width="118" height="26" rx="4" fill="#FFFFFF" fill-opacity="0.92"/>')
    parts.append(
        _dim_line(268, top_y, 268, bot_y, "H = 1.500 R", color="#0F172A", label_dx=-16, label_dy=5, anchor="end")
    )
    parts.append(f'<line x1="268" y1="{top_y:.2f}" x2="{cx - half_w:.2f}" y2="{top_y:.2f}" stroke="#94A3B8" stroke-width="1" stroke-dasharray="3 3"/>')
    parts.append(f'<line x1="268" y1="{bot_y:.2f}" x2="{cx:.2f}" y2="{bot_y:.2f}" stroke="#94A3B8" stroke-width="1" stroke-dasharray="3 3"/>')

    # Top frame thickness t = R/6 callout (inside right edge of top bar, white backing pill)
    tx_bar = cx + 98
    t_px = R / 6.0
    parts.append(f'<rect x="{tx_bar + 8}" y="{top_y + t_px/2 - 12:.1f}" width="76" height="22" rx="4" fill="#FFFFFF" fill-opacity="0.92"/>')
    parts.append(
        _dim_line(tx_bar, top_y, tx_bar, top_y + t_px, "t = R/6", color="#DC2626", label_dx=13, label_dy=4, anchor="start", font_size=13.5)
    )

    # Radial callout tags aligned cleanly outside right side of circumcircle (x = 1020)
    parts.append(f'<line x1="{cx + r_waist:.2f}" y1="{cy}" x2="1016" y2="{cy - 8}" stroke="#4F46E5" stroke-width="1.2"/>')
    parts.append(f'<circle cx="{cx + r_waist:.2f}" cy="{cy}" r="3.5" fill="#4F46E5"/>')
    parts.append(f'<rect x="1020" y="{cy - 24}" width="166" height="24" rx="4" fill="#FFFFFF" fill-opacity="0.94"/>')
    parts.append(f'<text x="1028" y="{cy - 7}" font-family="{MONO_STACK}" font-size="13.5" font-weight="600" fill="#4338CA">r_waist = 2R/15</text>')

    parts.append(f'<line x1="{cx + r_tip * 0.72:.2f}" y1="{cy + r_tip * 0.694:.2f}" x2="1016" y2="{cy + 96}" stroke="#0284C7" stroke-width="1.2"/>')
    parts.append(f'<circle cx="{cx + r_tip * 0.72:.2f}" cy="{cy + r_tip * 0.694:.2f}" r="3.5" fill="#0284C7"/>')
    parts.append(f'<rect x="1020" y="{cy + 78}" width="144" height="24" rx="4" fill="#FFFFFF" fill-opacity="0.94"/>')
    parts.append(f'<text x="1028" y="{cy + 95}" font-family="{MONO_STACK}" font-size="13.5" font-weight="600" fill="#0369A1">r_tip = 4R/9</text>')

    parts.append(f'<line x1="{cx + r_in * 0.56:.2f}" y1="{cy + r_in * 0.828:.2f}" x2="1016" y2="{cy + 206}" stroke="#0284C7" stroke-width="1.2"/>')
    parts.append(f'<circle cx="{cx + r_in * 0.56:.2f}" cy="{cy + r_in * 0.828:.2f}" r="3.5" fill="#0284C7"/>')
    parts.append(f'<rect x="1020" y="{cy + 188}" width="136" height="24" rx="4" fill="#FFFFFF" fill-opacity="0.94"/>')
    parts.append(f'<text x="1028" y="{cy + 205}" font-family="{MONO_STACK}" font-size="13.5" font-weight="600" fill="#0369A1">r_in = 2R/3</text>')

    parts.append(f'<line x1="{cx + R * 0.68:.2f}" y1="{cy + R * 0.733:.2f}" x2="1016" y2="{cy + 266}" stroke="#0284C7" stroke-width="1.2"/>')
    parts.append(f'<circle cx="{cx + R * 0.68:.2f}" cy="{cy + R * 0.733:.2f}" r="3.5" fill="#0284C7"/>')
    parts.append(f'<rect x="1020" y="{cy + 248}" width="240" height="24" rx="4" fill="#FFFFFF" fill-opacity="0.94"/>')
    parts.append(f'<text x="1028" y="{cy + 265}" font-family="{MONO_STACK}" font-size="13.5" font-weight="600" fill="#0369A1">R = 1.000 (Circumradius)</text>')

    # Bridge width callout along lower vertical ray (left side, completely clear of 150°!)
    by_call = cy + 0.50 * R
    hw_px = R / 48.0
    parts.append(f'<line x1="{cx - hw_px:.2f}" y1="{by_call:.2f}" x2="352" y2="{by_call + 84:.2f}" stroke="#DC2626" stroke-width="1.2"/>')
    parts.append(f'<rect x="184" y="{by_call + 72:.1f}" width="166" height="24" rx="4" fill="#FFFFFF" fill-opacity="0.95"/>')
    parts.append(f'<text x="344" y="{by_call + 89:.2f}" text-anchor="end" font-family="{MONO_STACK}" font-size="13.5" font-weight="600" fill="#DC2626">w = R/24 (t/4)</text>')

    # Linear Ray-Split 4 : 2 : 3 Diagram inside bottom of Panel 01
    rs_x, rs_y, rs_w, rs_h = 166, 1044, 1086, 36
    parts.append(
        f'<text x="{rs_x}" y="{rs_y - 16}" font-family="{FONT_STACK}" font-size="14.5" font-weight="600" '
        f'letter-spacing="0.5" fill="#1E293B">LINEAR RAY SPLIT ALONG 90° VERTEX AXIS   (4 : 2 : 3  =  9R/9  =  R)</text>'
    )
    w4 = rs_w * (4.0 / 9.0)
    w2 = rs_w * (2.0 / 9.0)
    w3 = rs_w * (3.0 / 9.0)
    parts.append(f'<rect x="{rs_x}" y="{rs_y}" width="{w4:.2f}" height="{rs_h}" fill="#0F172A"/>')
    parts.append(f'<rect x="{rs_x + w4:.2f}" y="{rs_y}" width="{w2:.2f}" height="{rs_h}" fill="#0284C7"/>')
    parts.append(f'<rect x="{rs_x + w4 + w2:.2f}" y="{rs_y}" width="{w3:.2f}" height="{rs_h}" fill="#64748B"/>')
    parts.append(
        f'<text x="{rs_x + w4 / 2:.1f}" y="{rs_y + 23}" text-anchor="middle" font-family="{MONO_STACK}" font-size="14" font-weight="600" fill="#FFFFFF">4 — Star Arm (4R/9)</text>'
    )
    parts.append(
        f'<text x="{rs_x + w4 + w2 / 2:.1f}" y="{rs_y + 23}" text-anchor="middle" font-family="{MONO_STACK}" font-size="14" font-weight="600" fill="#FFFFFF">2 — Bridge (2R/9)</text>'
    )
    parts.append(
        f'<text x="{rs_x + w4 + w2 + w3 / 2:.1f}" y="{rs_y + 23}" text-anchor="middle" font-family="{MONO_STACK}" font-size="14" font-weight="600" fill="#FFFFFF">3 — Frame Corner (R/3)</text>'
    )
    for frac, lbl, anc in [
        (0.0, "0 (Centroid)", "start"),
        (4.0 / 9.0, "r_tip = 4R/9", "middle"),
        (6.0 / 9.0, "r_in = 2R/3", "middle"),
        (1.0, "R = 1.000 (Apex)", "end"),
    ]:
        tx = rs_x + rs_w * frac
        parts.append(f'<line x1="{tx:.2f}" y1="{rs_y + rs_h}" x2="{tx:.2f}" y2="{rs_y + rs_h + 12}" stroke="#334155" stroke-width="1.4"/>')
        parts.append(
            f'<text x="{tx:.2f}" y="{rs_y + rs_h + 31}" text-anchor="{anc}" font-family="{MONO_STACK}" font-size="13.5" fill="#334155">{lbl}</text>'
        )

    # =======================================================================
    # Panel 02: 90° Bridge & Shoulder Junction Detail (Top Right)
    # =======================================================================
    p2x, p2y, p2w, p2h = 1358, 184, 946, 484
    parts.append(
        f'<text x="{p2x}" y="176" font-family="{FONT_STACK}" font-size="15.5" font-weight="600" '
        f'letter-spacing="0.8" fill="#475569">02 / BRIDGE &amp; SHOULDER JUNCTION DETAIL (90° RAY — ENLARGED)</text>'
    )
    parts.append(
        f'<rect x="{p2x}" y="{p2y}" width="{p2w}" height="{p2h}" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5"/>'
    )
    parts.append(
        f'<rect x="{p2x + 20}" y="{p2y + 48}" width="540" height="414" fill="url(#bp-grid-minor)" stroke="#E2E8F0" stroke-width="1"/>'
    )
    # Render huge zoomed Preset B centered so lower ray fills [y=252 .. y=624]
    zR = 540.0
    zcx = 1648.0
    zcy = 244.0  # r_waist=0.133*540=72 -> y=316; r_tip=240 -> y=484; r_in=360 -> y=604
    parts.append('<g clip-path="url(#bp-zoom-clip)">')
    parts.append(
        f'<path d="{preset_b_path(zcx, zcy, zR)}" fill="#0F172A" fill-opacity="0.16" '
        f'stroke="#0F172A" stroke-width="2.6" fill-rule="nonzero"/>'
    )
    # Phantom star tip continuation (dashed cyan)
    zwx = (2.0 * zR / 15.0) * math.sqrt(3.0) / 2.0
    zwy = zcy + (2.0 * zR / 15.0) * 0.5
    z_tip_y = zcy + 4.0 * zR / 9.0
    z_in_y = zcy + 2.0 * zR / 3.0
    z_hw = zR / 48.0
    z_u = (zwx - z_hw) / zwx
    z_sh_y = zwy + z_u * (z_tip_y - zwy)
    z_join_y = z_in_y - z_hw * math.sqrt(3.0)

    parts.append(
        f'<line x1="{zcx - zwx:.2f}" y1="{zwy:.2f}" x2="{zcx}" y2="{z_tip_y:.2f}" '
        f'stroke="#0284C7" stroke-width="1.5" stroke-dasharray="6 4"/>'
    )
    parts.append(
        f'<line x1="{zcx + zwx:.2f}" y1="{zwy:.2f}" x2="{zcx}" y2="{z_tip_y:.2f}" '
        f'stroke="#0284C7" stroke-width="1.5" stroke-dasharray="6 4"/>'
    )
    # Centerline
    parts.append(
        f'<line x1="{zcx}" y1="{p2y + 48}" x2="{zcx}" y2="{p2y + 462}" '
        f'stroke="#64748B" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    # Horizontal intersection markers
    for yy, col in [(zwy, "#4F46E5"), (z_sh_y, "#DC2626"), (z_tip_y, "#0284C7"), (z_join_y, "#0D9488"), (z_in_y, "#0284C7")]:
        parts.append(f'<line x1="{p2x + 20}" y1="{yy:.2f}" x2="{p2x + 560}" y2="{yy:.2f}" stroke="{col}" stroke-width="1.0" stroke-dasharray="4 4" opacity="0.7"/>')
    # Highlight junction dots
    for dx in (-z_hw, +z_hw):
        parts.append(f'<circle cx="{zcx + dx:.2f}" cy="{z_sh_y:.2f}" r="4.5" fill="#DC2626"/>')
        parts.append(f'<circle cx="{zcx + dx:.2f}" cy="{z_join_y:.2f}" r="4.5" fill="#0D9488"/>')
    parts.append(f'<circle cx="{zcx}" cy="{z_tip_y:.2f}" r="4.5" fill="#0284C7"/>')
    parts.append(f'<circle cx="{zcx}" cy="{z_in_y:.2f}" r="4.5" fill="#0284C7"/>')
    # Bridge width double bracket with crisp white pill
    mid_by = (z_sh_y + z_join_y) / 2.0
    parts.append(f'<rect x="{zcx + 56:.1f}" y="{mid_by - 12:.1f}" width="84" height="24" rx="4" fill="#FFFFFF" fill-opacity="0.95"/>')
    parts.append(
        _dim_line(zcx - z_hw, mid_by, zcx + z_hw, mid_by, "w = R/24", color="#DC2626", label_dx=64, label_dy=5, anchor="start", font_size=13.5)
    )
    parts.append("</g>")

    # Clean right-hand legend inside Panel 02 (no crowding!)
    parts.append(
        f'<text x="1946" y="{p2y + 36}" font-family="{FONT_STACK}" font-size="14" font-weight="600" fill="#1E293B">KEY INTERSECTION RADII</text>'
    )
    z_labels = [
        (zwy, "#4F46E5", "r_waist · cos 60° = 0.0667 R", "(waist vertex corner)"),
        (z_sh_y, "#DC2626", "r_shoulder = 0.3763 R", "(arm meets bridge ±w/2)"),
        (z_tip_y, "#0284C7", "r_tip = 4R/9 = 0.4444 R", "(phantom straight-edge tip)"),
        (z_join_y, "#0D9488", "r_join = 0.6306 R", "(bridge meets inner wall)"),
        (z_in_y, "#0284C7", "r_in = 2R/3 = 0.6667 R", "(phantom inner corner)"),
    ]
    for i, (yy, col, line1, line2) in enumerate(z_labels):
        ly = p2y + 84 + i * 74
        parts.append(f'<line x1="1918" y1="{yy:.2f}" x2="1940" y2="{ly - 4:.2f}" stroke="{col}" stroke-width="1.2" opacity="0.8"/>')
        parts.append(f'<circle cx="1948" cy="{ly - 4}" r="4.5" fill="{col}"/>')
        parts.append(
            f'<text x="1962" y="{ly}" font-family="{MONO_STACK}" font-size="13.5" font-weight="600" fill="{col}">{line1}</text>'
        )
        parts.append(
            f'<text x="1962" y="{ly + 20}" font-family="{FONT_STACK}" font-size="13" fill="#475569">{line2}</text>'
        )
    parts.append(
        f'<text x="{p2x + 20}" y="{p2y + 34}" font-family="{MONO_STACK}" font-size="12.5" fill="#64748B">Zoom R = 540 u  |  Straight segments (no Bezier curves)</text>'
    )

    # =======================================================================
    # Panel 03: Horizontal Lockup, Clearspace & 180° Orientation (Mid Right)
    # =======================================================================
    p3x, p3y, p3w, p3h = 1358, 704, 946, 482
    parts.append(
        f'<text x="{p3x}" y="696" font-family="{FONT_STACK}" font-size="15.5" font-weight="600" '
        f'letter-spacing="0.8" fill="#475569">03 / LOCKUP CLEARSPACE &amp; 180° ORIENTATION</text>'
    )
    parts.append(
        f'<rect x="{p3x}" y="{p3y}" width="{p3w}" height="{p3h}" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5"/>'
    )
    # Clearspace zone (outer tinted margin, dashed boundary)
    cs_x, cs_y, cs_w, cs_h = 1396, 756, 870, 260
    pad = 42
    parts.append(
        f'<rect x="{cs_x}" y="{cs_y}" width="{cs_w}" height="{cs_h}" fill="#0284C7" fill-opacity="0.06" '
        f'stroke="#0284C7" stroke-width="1.3" stroke-dasharray="6 4"/>'
    )
    parts.append(
        f'<rect x="{cs_x + pad}" y="{cs_y + pad}" width="{cs_w - 2 * pad}" height="{cs_h - 2 * pad}" '
        f'fill="#FFFFFF" stroke="#94A3B8" stroke-width="1" stroke-dasharray="3 3"/>'
    )
    parts.append(
        f'<text x="{cs_x + 10}" y="{cs_y + 24}" font-family="{MONO_STACK}" font-size="12.5" font-weight="600" fill="#0369A1">CLEARSPACE MARGIN: c = 0.25 H</text>'
    )
    # Mini lockup centered inside inner clearspace box
    lr = 98.0
    l_cx = cs_x + pad + 108
    l_cy = bbox_center_cy(cs_y + cs_h / 2.0, lr, inverted=True)
    parts.append(f'<path d="{preset_b_path(l_cx, l_cy, lr)}" fill="#0F172A" fill-rule="nonzero"/>')
    parts.append(f'<rect x="{cs_x + pad + 218}" y="{cs_y + pad + 24}" width="2.5" height="{cs_h - 2 * pad - 48}" fill="#0F172A"/>')
    wm3, wm3_w = adwaitham_wordmark(cs_x + pad + 248, cs_y + pad + 42, height=54.0, fill="#0F172A")
    parts.append(wm3)
    parts.append(
        tagline_svg(
            cs_x + pad + 248 + wm3_w / 2.0,
            cs_y + pad + 132,
            font_size=16.5,
            letter_spacing=5.5,
            dot_gap=22.0,
            fill="#334155",
            weight=400,
        )
    )
    # Cap/baseline guide lines
    parts.append(
        f'<text x="{cs_x + cs_w - 8}" y="{cs_y + cs_h + 22}" text-anchor="end" '
        f'font-family="{MONO_STACK}" font-size="12.5" fill="#475569">Wordmark cap-line = 0.36 H  •  Tagline tracked all-caps</text>'
    )

    # 180° Orientation comparison bar (Prior 0° vs Active 180°)
    ob_y = 1056
    parts.append(
        f'<rect x="1396" y="{ob_y}" width="870" height="106" rx="10" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.2"/>'
    )
    parts.append(
        f'<text x="1424" y="{ob_y + 30}" font-family="{FONT_STACK}" font-size="13.5" font-weight="600" '
        f'letter-spacing="0.6" fill="#475569">ORIENTATION UPDATE</text>'
    )
    # Prior 0° upright (faded)
    pr = 30.0
    parts.append(
        f'<path d="{preset_b_path(1460, bbox_center_cy(ob_y + 66, pr, inverted=False), pr, rotation_deg=180.0)}" '
        f'fill="#94A3B8" fill-rule="nonzero"/>'
    )
    parts.append(
        f'<text x="1504" y="{ob_y + 60}" font-family="{FONT_STACK}" font-size="14" font-weight="600" fill="#64748B">Prior (0°)</text>'
    )
    parts.append(
        f'<text x="1504" y="{ob_y + 80}" font-family="{MONO_STACK}" font-size="12" fill="#94A3B8">Apex 270° (Up)</text>'
    )
    # Crisp vector rotation badge arrow
    parts.append(f'<rect x="1648" y="{ob_y + 49}" width="88" height="32" rx="16" fill="#E0F2FE" stroke="#7DD3FC" stroke-width="1"/>')
    parts.append(
        f'<text x="1692" y="{ob_y + 70}" text-anchor="middle" font-family="{MONO_STACK}" font-size="13" font-weight="600" fill="#0369A1">180° →</text>'
    )
    # Active 180° point-down
    parts.append(
        f'<path d="{preset_b_path(1786, bbox_center_cy(ob_y + 66, pr, inverted=True), pr)}" '
        f'fill="#0F172A" fill-rule="nonzero"/>'
    )
    parts.append(
        f'<text x="1830" y="{ob_y + 60}" font-family="{FONT_STACK}" font-size="14" font-weight="600" fill="#0F172A">Active (180° Down)</text>'
    )
    parts.append(
        f'<text x="1830" y="{ob_y + 80}" font-family="{MONO_STACK}" font-size="12" fill="#0284C7">Apex 90° • Ref Match</text>'
    )
    # Badge right
    parts.append(
        f'<rect x="2092" y="{ob_y + 47}" width="150" height="36" rx="18" fill="#0284C7" fill-opacity="0.12" stroke="#0284C7" stroke-width="1.2"/>'
    )
    parts.append(
        f'<text x="2167" y="{ob_y + 70}" text-anchor="middle" font-family="{MONO_STACK}" font-size="12.5" font-weight="600" fill="#0369A1">APPROVED SPEC</text>'
    )

    # =======================================================================
    # Panel 04: Geometric Specification, Colorways & Scale Rules (Bottom)
    # =======================================================================
    p4x, p4y, p4w, p4h = 96, 1226, 2208, 352
    parts.append(
        f'<text x="{p4x}" y="1218" font-family="{FONT_STACK}" font-size="15.5" font-weight="600" '
        f'letter-spacing="0.8" fill="#475569">04 / PARAMETRIC SPECIFICATION, COLORWAY TOKENS &amp; VECTOR SCALE RULES</text>'
    )
    parts.append(
        f'<rect x="{p4x}" y="{p4y}" width="{p4w}" height="{p4h}" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5"/>'
    )
    # Column dividers
    parts.append(f'<line x1="870" y1="{p4y + 24}" x2="870" y2="{p4y + p4h - 24}" stroke="#E2E8F0" stroke-width="1.5"/>')
    parts.append(f'<line x1="1584" y1="{p4y + 24}" x2="1584" y2="{p4y + p4h - 24}" stroke="#E2E8F0" stroke-width="1.5"/>')

    # Col 1: Parametric table
    parts.append(
        f'<text x="132" y="{p4y + 44}" font-family="{FONT_STACK}" font-size="14.5" font-weight="600" fill="#0F172A">PARAMETRIC EQUATIONS (R = 1.000)</text>'
    )
    spec_rows = [
        ("Outer frame thickness  t", "R / 6", "0.1667 R"),
        ("Inner circumradius  r_in", "2R / 3", "0.6667 R"),
        ("Star tip radius  r_tip", "4R / 9", "0.4444 R"),
        ("Star waist radius  r_waist", "2R / 15 (0.30 × r_tip)", "0.1333 R"),
        ("Ray bridge width  w", "R / 24 (t / 4)", "0.0417 R"),
        ("Shoulder join  r_shoulder", "straight arm ∩ ±w/2", "0.3763 R"),
        ("Inner wall join  r_join", "r_in − (w/2)·√3", "0.6306 R"),
        ("Bounding box  W : H", "√3 R : 1.500 R", "1.1547 : 1"),
        ("Vertex / Waist angles", "90°, 210°, 330°  /  30°, 150°, 270°", "180° rot"),
    ]
    for i, (k, formula, val) in enumerate(spec_rows):
        ry = p4y + 78 + i * 29.5
        if i % 2 == 0:
            parts.append(f'<rect x="128" y="{ry - 17}" width="708" height="25" fill="#F8FAFC"/>')
        parts.append(f'<text x="136" y="{ry}" font-family="{FONT_STACK}" font-size="13.5" fill="#334155">{k}</text>')
        parts.append(f'<text x="430" y="{ry}" font-family="{MONO_STACK}" font-size="13" fill="#0369A1">{formula}</text>')
        parts.append(f'<text x="826" y="{ry}" text-anchor="end" font-family="{MONO_STACK}" font-size="13" font-weight="600" fill="#0F172A">{val}</text>')

    # Col 2: Colorway swatches
    parts.append(
        f'<text x="906" y="{p4y + 44}" font-family="{FONT_STACK}" font-size="14.5" font-weight="600" fill="#0F172A">OFFICIAL COLORWAY TOKENS</text>'
    )
    swatches = [
        ("Primary Mono", "#000000 on #FFFFFF", "#FFFFFF", "#000000"),
        ("Inverted Mono", "#FFFFFF on #000000", "#000000", "#FFFFFF"),
        ("Electric Cyan / Navy", "#00A0FE on #0B1027", "#0B1027", "#00A0FE"),
        ("Amber Orange / Charcoal", "#FE7900 on #191513", "#191513", "#FE7900"),
        ("Mint Teal / Deep Teal", "#00E0B6 on #041316", "#041316", "#00E0B6"),
        ("Gradient App Icon", "#6B21A8 → #3730A3 → #0284C7", "url(#bp-app-grad)", "#FFFFFF"),
    ]
    for i, (name, hexes, bg, fg) in enumerate(swatches):
        sy = p4y + 68 + i * 44
        parts.append(
            f'<rect x="906" y="{sy}" width="34" height="34" rx="6" fill="{bg}" stroke="#CBD5E1" stroke-width="1"/>'
        )
        parts.append(
            f'<path d="{preset_b_path(923, bbox_center_cy(sy + 17, 13.0, True), 13.0)}" fill="{fg}" fill-rule="nonzero"/>'
        )
        parts.append(f'<text x="954" y="{sy + 14}" font-family="{FONT_STACK}" font-size="14" font-weight="600" fill="#0F172A">{name}</text>')
        parts.append(f'<text x="954" y="{sy + 31}" font-family="{MONO_STACK}" font-size="12.5" fill="#475569">{hexes}</text>')

    # Col 3: Vector Topology & Scale Tiers
    parts.append(
        f'<text x="1620" y="{p4y + 44}" font-family="{FONT_STACK}" font-size="14.5" font-weight="600" fill="#0F172A">VECTOR TOPOLOGY &amp; SCALE RULES</text>'
    )
    rules = [
        ("Compound Path:", "4 closed subpaths (CW outer + 3 CCW holes)"),
        ("Fill Rule Safe:", "Works identically in nonzero &amp; evenodd"),
        ("Wordmark:", "Custom geometric sans (chevron Λ, no crossbar)"),
        ("Tagline:", "DESIGN • BUILD • EVOLVE (widely tracked)"),
    ]
    for i, (rk, rv) in enumerate(rules):
        ry = p4y + 78 + i * 28
        parts.append(f'<text x="1620" y="{ry}" font-family="{FONT_STACK}" font-size="13.5" font-weight="600" fill="#1E293B">{rk}</text>')
        parts.append(f'<text x="1748" y="{ry}" font-family="{FONT_STACK}" font-size="13.5" fill="#475569">{rv}</text>')

    # Connected vs Unconnected micro comparison cards
    for idx, (cx_card, title, desc, conn) in enumerate([
        (1620, "≥ 24 px — Connected", "Preset B ray bridges (full / light)", True),
        (1956, "16 px — Unconnected", "Floating star cutout (3 subpaths)", False),
    ]):
        parts.append(
            f'<rect x="{cx_card}" y="{p4y + 194}" width="312" height="126" rx="10" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.2"/>'
        )
        parts.append(
            f'<path d="{preset_b_path(cx_card + 62, bbox_center_cy(p4y + 257, 44.0, True), 44.0, connected=conn)}" '
            f'fill="#0F172A" fill-rule="nonzero"/>'
        )
        parts.append(
            f'<text x="{cx_card + 116}" y="{p4y + 248}" font-family="{FONT_STACK}" font-size="14" font-weight="600" fill="#0F172A">{title}</text>'
        )
        parts.append(
            f'<text x="{cx_card + 116}" y="{p4y + 270}" font-family="{FONT_STACK}" font-size="12.5" fill="#475569">{desc}</text>'
        )
        sub_txt = "4 subpaths" if conn else "3 subpaths"
        parts.append(
            f'<text x="{cx_card + 116}" y="{p4y + 292}" font-family="{MONO_STACK}" font-size="12" fill="#0284C7">{sub_txt} • Point-down</text>'
        )

    # Footer
    parts.append(
        f'<text x="1200" y="1620" text-anchor="middle" font-family="{FONT_STACK}" font-size="16" '
        f'font-weight="400" fill="#64748B">'
        f'ADWAITHAM  •  DESIGN • BUILD • EVOLVE  •  Brand Logo Blueprint — 180° Inverted Preset B (2400 × 1656 px)</text>'
    )

    return _svg_wrap(W, H, "\n".join(parts), defs=defs, bg="#F8FAFC")


# ---------------------------------------------------------------------------
# Main Entry
# ---------------------------------------------------------------------------

def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {
        "adwaitham-mark-dark.svg": build_standalone_mark("#000000", connected=True, size=512),
        "adwaitham-mark-light.svg": build_standalone_mark("#FFFFFF", connected=True, size=512),
        "adwaitham-mark-unconnected.svg": build_standalone_mark("#000000", connected=False, size=512),
        "adwaitham-lockup-horizontal-dark.svg": build_horizontal_lockup("#000000", "#111827"),
        "adwaitham-brand-mark.svg": build_brand_mark_sheet(),
        "adwaitham-brand-logo-blueprint.svg": build_brand_logo_blueprint(),
    }
    for name, content in outputs.items():
        path = OUT_DIR / name
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {path} ({len(content):,} bytes)")


if __name__ == "__main__":
    main()
