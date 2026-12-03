import sys
from PIL import Image, ImageDraw, ImageFont

# ─── Colour palette ───
PAPER = (0xF7, 0xF1, 0xE3)      # #F7F1E3
INK   = (0x14, 0x21, 0x3D)      # #14213D
RED   = (0xC1, 0x27, 0x2D)      # #C1272D
NAVY  = (0x1B, 0x2A, 0x4A)      # #1B2A4A
TEAL  = (0x0E, 0x7C, 0x7B)      # #0E7C7B
GOLD  = (0xD9, 0xA4, 0x41)      # #D9A441
WHITE = (0xFF, 0xFF, 0xFF)

# ─── Font loading ───
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"

def load_fonts():
    """Return dict of (font, size) tuples for common sizes."""
    fonts = {}
    for name, path in [("bold", FONT_DIR + "DejaVuSans-Bold.ttf"),
                       ("regular", FONT_DIR + "DejaVuSans.ttf")]:
        for sz in (12, 14, 16, 18, 20, 22, 24, 28, 32, 36, 40, 48, 56):
            fonts[(name, sz)] = ImageFont.truetype(path, sz)
    return fonts

FONTS = load_fonts()

def get_font(weight, size):
    return FONTS[(weight, size)]

# ─── Text wrapping helpers ───
def wrap_text(draw, text, font, max_width):
    """Wrap text to fit within max_width. Returns list of lines."""
    words = text.split()
    lines = []
    current = []
    for w in words:
        test = " ".join(current + [w])
        if draw.textlength(test, font=font) <= max_width:
            current.append(w)
        else:
            if current:
                lines.append(" ".join(current))
            current = [w]
    if current:
        lines.append(" ".join(current))
    return lines

def draw_wrapped(draw, xy, lines, font, fill, leading=4):
    """Draw multiple lines of text with leading."""
    x, y = xy
    for line in lines:
        draw.text((int(x), int(y)), line, font=font, fill=fill)
        y += font.size + leading

# ─── Geometric icon helpers ───
def draw_icon_train(draw, cx, cy, size, fill):
    """Armoured train: rectangle + wheels."""
    s = size
    r = int(s * 0.5)
    # engine body
    draw.rectangle([int(cx - r), int(cy - r), int(cx + r), int(cy + int(r * 0.6))], fill=fill)
    # cab
    draw.rectangle([int(cx - int(r * 0.4)), int(cy - int(r * 1.2)), int(cx + int(r * 0.4)), int(cy - r)], fill=fill)
    # wheels
    wheel_r = int(r * 0.18)
    for wx in (cx - int(r * 0.35), cx, cx + int(r * 0.35)):
        draw.ellipse([int(wx - wheel_r), int(cy + int(r * 0.6) - wheel_r),
                      int(wx + wheel_r), int(cy + int(r * 0.6) + wheel_r)], fill=INK)

def draw_icon_handshake(draw, cx, cy, size, fill):
    """Two hands shaking: two curved shapes."""
    s = size
    r = int(s * 0.5)
    # left hand
    draw.arc([int(cx - r), int(cy - r), int(cx), int(cy + r)], 30, 150, fill=fill, width=int(max(2, s * 0.12)))
    # right hand
    draw.arc([int(cx), int(cy - r), int(cx + r), int(cy + r)], 30, 150, fill=fill, width=int(max(2, s * 0.12)))

def draw_icon_boat(draw, cx, cy, size, fill):
    """Simple boat hull + mast."""
    s = size
    r = int(s * 0.5)
    # hull
    draw.ellipse([int(cx - r), int(cy), int(cx + r), int(cy + int(r * 0.6))], fill=fill)
    # mast
    draw.line([int(cx), int(cy - r), int(cx), int(cy)], fill=fill, width=int(max(2, s * 0.1)))
    # sail
    draw.polygon([(int(cx), int(cy - r)), (int(cx + r * 0.6), int(cy - int(r * 0.4))), (int(cx), int(cy - int(r * 0.4)))], fill=fill)

def draw_icon_wave(draw, cx, cy, size, fill):
    """Tsunami wave: curved line."""
    s = size
    r = int(s * 0.5)
    pts = []
    for i in range(5):
        x = cx - r + int(i * r * 0.5)
        y = cy + int(r * 0.3 * (1 if i % 2 == 0 else -1))
        pts.append((x, y))
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i + 1]], fill=fill, width=int(max(2, s * 0.12)))

def draw_icon_gavel(draw, cx, cy, size, fill):
    """Gavel: rectangle head + handle."""
    s = size
    r = int(s * 0.5)
    # head
    draw.rectangle([int(cx - r), int(cy - r), int(cx + r), int(cy - int(r * 0.3))], fill=fill)
    # handle
    draw.line([int(cx), int(cy - int(r * 0.3)), int(cx), int(cy + r)], fill=fill, width=int(max(2, s * 0.1)))

def draw_icon_un(draw, cx, cy, size, fill):
    """UN globe: circle + cross lines."""
    s = size
    r = int(s * 0.5)
    draw.ellipse([int(cx - r), int(cy - r), int(cx + r), int(cy + r)], outline=fill, width=int(max(2, s * 0.1)))
    draw.line([int(cx), int(cy - r), int(cx), int(cy + r)], fill=fill, width=int(max(1, s * 0.08)))
    draw.line([int(cx - r), int(cy), int(cx + r), int(cy)], fill=fill, width=int(max(1, s * 0.08)))
    draw.line([int(cx - int(r * 0.7)), int(cy - int(r * 0.7)), int(cx + int(r * 0.7)), int(cy + int(r * 0.7))], fill=fill, width=int(max(1, s * 0.08)))
    draw.line([int(cx - int(r * 0.7)), int(cy + int(r * 0.7)), int(cx + int(r * 0.7)), int(cy - int(r * 0.7))], fill=fill, width=int(max(1, s * 0.08)))

# ─── Category chip ───
def draw_chip(draw, x, y, text, font, bg_color, padding_x=8, padding_y=4, radius=6):
    """Draw rounded rectangle chip with white bold text."""
    tw = draw.textlength(text, font=font)
    th = font.size
    w = int(tw) + 2 * padding_x
    h = th + 2 * padding_y
    # rounded rect via polygon approximation
    draw.rounded_rectangle([int(x), int(y), int(x + w), int(y + h)], radius=radius, fill=bg_color)
    draw.text((int(x + padding_x), int(y + padding_y)), text, font=font, fill=WHITE)
    return w, h

# ─── Story data ───
STORIES = [
    {
        "cat": "DIPLOMACY",
        "cat_color": TEAL,
        "headline": "Kim Jong Un arrives in Beijing for first China state visit in 15 years",
        "summary": "North Korean leader meets Xi Jinping; both pledge stronger economic and diplomatic ties.",
        "icon": draw_icon_train,
    },
    {
        "cat": "OBITUARY",
        "cat_color": NAVY,
        "headline": "Warren Buffett dies at 96; world mourns legendary investor",
        "summary": "Berkshire Hathaway chairman shaped modern capitalism; tributes pour in globally.",
        "icon": draw_icon_gavel,  # using gavel as business symbol
    },
    {
        "cat": "TRAGEDY",
        "cat_color": RED,
        "headline": "Hundreds feared dead as migrant boat capsizes off Mauritania",
        "summary": "Vessel carrying migrants overturns in Atlantic; rescue operations underway.",
        "icon": draw_icon_boat,
    },
    {
        "cat": "DISASTER",
        "cat_color": RED,
        "headline": "Magnitude 7.5 earthquake strikes Aleutian Islands; tsunami warning issued",
        "summary": "Powerful quake off Alaska coast triggers Pacific tsunami alert.",
        "icon": draw_icon_wave,
    },
    {
        "cat": "POLITICS",
        "cat_color": GOLD,
        "headline": "US House passes bill to force release of Epstein files",
        "summary": "Legislation heads to President Trump after Senate approval.",
        "icon": draw_icon_gavel,
    },
    {
        "cat": "INVESTIGATION",
        "cat_color": NAVY,
        "headline": "UN finds reasonable grounds Israel committed war crimes in Lebanon",
        "summary": "Investigation cites evidence of crimes against humanity during conflict.",
        "icon": draw_icon_un,
    },
]

TICKER_ITEMS = [
    "India's Lok Sabha passes Delimitation Bill (363 votes, 850 seats, 33% women's quota)",
    "Actor Michael Caine dies at 93",
    "Lionel Messi's defending champions Miami knocked out of MLS Cup playoffs",
    "India-New Zealand Test series ends in a draw",
    "Brent crude climbs above $96 a barrel amid Strait of Hormuz tensions",
]

# ─── Variant 1: Front Page ───
def draw_variant1(img, draw):
    W, H = img.size
    margin = 48
    gutter = 32
    
    # Background
    draw.rectangle([0, 0, W, H], fill=PAPER)
    
    # Masthead band
    masthead_h = 100
    draw.rectangle([0, 0, W, masthead_h], fill=NAVY)
    # Title
    title_font = get_font("bold", 36)
    title = "THE WORLD IN ONE IMAGE"
    tw = draw.textlength(title, font=title_font)
    draw.text((int((W - tw) / 2), 16), title, font=title_font, fill=WHITE)
    # Date line
    date_font = get_font("regular", 20)
    date_str = "THURSDAY 3 DECEMBER 2026"
    dw = draw.textlength(date_str, font=date_font)
    draw.text((int((W - dw) / 2), 60), date_str, font=date_font, fill=GOLD)
    # Thin double rule
    y_rule = masthead_h - 4
    draw.line([margin, y_rule, W - margin, y_rule], fill=WHITE, width=1)
    draw.line([margin, y_rule + 2, W - margin, y_rule + 2], fill=WHITE, width=1)
    
    y = masthead_h + 24
    
    # Lead story (story 0) full-width
    lead = STORIES[0]
    chip_font = get_font("bold", 14)
    headline_font = get_font("bold", 32)
    summary_font = get_font("regular", 18)
    icon_size = 28
    
    # Category chip
    chip_w, chip_h = draw_chip(draw, margin, y, lead["cat"], chip_font, lead["cat_color"])
    # Icon next to chip
    icon_x = margin + chip_w + 12
    icon_y = y + chip_h // 2
    lead["icon"](draw, icon_x, icon_y, icon_size, lead["cat_color"])
    
    y += chip_h + 12
    
    # Headline (up to 2 lines)
    max_w = W - 2 * margin
    hl_lines = wrap_text(draw, lead["headline"], headline_font, max_w)
    hl_lines = hl_lines[:2]
    draw_wrapped(draw, (margin, y), hl_lines, headline_font, INK, leading=6)
    y += len(hl_lines) * (headline_font.size + 6) + 8
    
    # Summary (2 lines)
    sum_lines = wrap_text(draw, lead["summary"], summary_font, max_w)
    sum_lines = sum_lines[:2]
    draw_wrapped(draw, (margin, y), sum_lines, summary_font, INK, leading=4)
    y += len(sum_lines) * (summary_font.size + 4) + 24
    
    # 2x2 grid for stories 1-4 (indices 1,2,3,4)
    grid_stories = STORIES[1:5]
    col_w = (W - 2 * margin - gutter) // 2
    row_h = 200
    
    for row in range(2):
        for col in range(2):
            idx = row * 2 + col
            if idx >= len(grid_stories):
                continue
            s = grid_stories[idx]
            x = margin + col * (col_w + gutter)
            y_row = y + row * (row_h + gutter)
            
            # Panel background subtle
            draw.rectangle([x, y_row, x + col_w, y_row + row_h], outline=(0xDD, 0xCC, 0xBB), width=1)
            
            inner_x = x + 16
            inner_y = y_row + 16
            inner_w = col_w - 32
            
            # Chip
            cw, ch = draw_chip(draw, inner_x, inner_y, s["cat"], chip_font, s["cat_color"])
            # Icon
            ix = inner_x + cw + 10
            iy = inner_y + ch // 2
            s["icon"](draw, ix, iy, 20, s["cat_color"])
            
            inner_y += ch + 10
            
            # Headline (1 line max, but wrap to 2 if needed)
            hl_f = get_font("bold", 18)
            hl_l = wrap_text(draw, s["headline"], hl_f, inner_w)
            hl_l = hl_l[:2]
            draw_wrapped(draw, (inner_x, inner_y), hl_l, hl_f, INK, leading=4)
            inner_y += len(hl_l) * (hl_f.size + 4) + 6
            
            # One-liner summary
            sum_f = get_font("regular", 13)
            sum_l = wrap_text(draw, s["summary"], sum_f, inner_w)
            sum_l = sum_l[:1]
            draw_wrapped(draw, (inner_x, inner_y), sum_l, sum_f, INK, leading=3)
    
    y += 2 * (row_h + gutter) + 24
    
    # Bottom ticker strip
    ticker_h = 100
    draw.rectangle([0, y, W, y + ticker_h], fill=NAVY)
    
    # Story 6 headline on left
    ticker_font = get_font("bold", 16)
    ticker_x = margin
    ticker_y = y + 16
    s6 = STORIES[5]
    cw, ch = draw_chip(draw, ticker_x, ticker_y, s6["cat"], chip_font, s6["cat_color"])
    ticker_x += cw + 12
    hl6 = wrap_text(draw, s6["headline"], ticker_font, W - ticker_x - margin)
    hl6 = hl6[:1]
    draw_wrapped(draw, (ticker_x, ticker_y), hl6, ticker_font, WHITE, leading=4)
    
    # Ticker items scrolling right side
    ticker_item_font = get_font("regular", 14)
    items_text = "  |  ".join(TICKER_ITEMS[:3])  # first three
    # Wrap if needed
    item_lines = wrap_text(draw, items_text, ticker_item_font, W // 2)
    item_y = y + ticker_h // 2 - (len(item_lines) * (ticker_item_font.size + 2)) // 2
    for line in item_lines:
        lw = draw.textlength(line, font=ticker_item_font)
        draw.text((int(W - margin - lw), int(item_y)), line, font=ticker_item_font, fill=GOLD)
        item_y += ticker_item_font.size + 2
    
    y += ticker_h + 16
    
    # Footer
    footer_font = get_font("regular", 12)
    footer = "All stories first reported 3 December 2026"
    fw = draw.textlength(footer, font=footer_font)
    draw.text((int((W - fw) / 2), int(y)), footer, font=footer_font, fill=INK)

# ─── Main dispatcher ───
def main():
    variant = sys.argv[1] if len(sys.argv) > 1 else "1"
    draw_fn = globals().get("draw_variant" + variant)
    if not draw_fn:
        print(f"Unknown variant: {variant}", file=sys.stderr)
        sys.exit(1)
    
    img = Image.new("RGB", (1024, 1024), PAPER)
    draw = ImageDraw.Draw(img)
    draw_fn(img, draw)
    
    fname = f"variant_{variant}.png"
    img.save(fname)
    size = img.width * img.height * 3  # RGB bytes
    print(f"wrote {fname} 1024x1024 bytes {size}")

import sys
from PIL import Image, ImageDraw, ImageFont

# Colors
PAPER = (0xF7, 0xF1, 0xE3)
INK = (0x14, 0x21, 0x3D)
RED = (0xC1, 0x27, 0x2D)
NAVY = (0x1B, 0x2A, 0x4A)
TEAL = (0x0E, 0x7C, 0x7B)
GOLD = (0xD9, 0xA4, 0x41)
WHITE = (0xFF, 0xFF, 0xFF)

# Font cache
_FONTS = {}

def load_fonts():
    global _FONTS
    bold_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    reg_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    for size in (14, 16, 18, 20, 22, 24, 28, 32, 36, 40, 48, 56, 64):
        _FONTS[("bold", size)] = ImageFont.truetype(bold_path, size)
        _FONTS[("regular", size)] = ImageFont.truetype(reg_path, size)

def get_font(weight, size):
    return _FONTS.get((weight, size)) or ImageFont.load_default()

def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    cur = []
    for w in words:
        test = " ".join(cur + [w])
        if draw.textlength(test, font=font) <= max_width:
            cur.append(w)
        else:
            if cur:
                lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    return lines

def draw_wrapped(draw, xy, lines, font, fill, leading=4):
    x, y = xy
    for line in lines:
        draw.text((int(x), int(y)), line, font=font, fill=fill)
        y += font.size + leading

def draw_icon_train(draw, cx, cy, size, fill):
    r = int(size * 0.5)
    # engine
    draw.rectangle([int(cx - r), int(cy - r), int(cx), int(cy + r)], fill=fill)
    # cab
    draw.rectangle([int(cx), int(cy - r), int(cx + r), int(cy)], fill=fill)
    # wheels
    for wx in (cx - r, cx - r//2, cx + r//2, cx + r):
        draw.ellipse([int(wx - 4), int(cy + r - 4), int(wx + 4), int(cy + r + 4)], fill=INK)

def draw_icon_handshake(draw, cx, cy, size, fill):
    r = int(size * 0.4)
    # left hand
    draw.ellipse([int(cx - r - 6), int(cy - 6), int(cx - 6), int(cy + 6)], fill=fill)
    draw.rectangle([int(cx - r - 6), int(cy - 4), int(cx - 6), int(cy + 4)], fill=fill)
    # right hand
    draw.ellipse([int(cx + 6), int(cy - 6), int(cx + r + 6), int(cy + 6)], fill=fill)
    draw.rectangle([int(cx + 6), int(cy - 4), int(cx + r + 6), int(cy + 4)], fill=fill)
    # shake lines
    draw.line([int(cx - 10), int(cy), int(cx + 10), int(cy)], fill=fill, width=2)

def draw_icon_boat(draw, cx, cy, size, fill):
    r = int(size * 0.5)
    # hull
    draw.polygon([
        (int(cx - r), int(cy)),
        (int(cx + r), int(cy)),
        (int(cx + r//2), int(cy + r//2)),
        (int(cx - r//2), int(cy + r//2))
    ], fill=fill)
    # mast
    draw.line([int(cx), int(cy), int(cx), int(cy - r)], fill=fill, width=2)
    # sail
    draw.polygon([
        (int(cx), int(cy - r)),
        (int(cx + r//2), int(cy - r//2)),
        (int(cx), int(cy - r//2))
    ], fill=fill)

def draw_icon_wave(draw, cx, cy, size, fill):
    r = int(size * 0.5)
    for i in range(3):
        y = cy + (i - 1) * int(r * 0.6)
        draw.arc([int(cx - r), int(y - r), int(cx + r), int(y + r)], 0, 180, fill=fill, width=3)

def draw_icon_gavel(draw, cx, cy, size, fill):
    r = int(size * 0.5)
    # head
    draw.rectangle([int(cx - r), int(cy - r//2), int(cx + r), int(cy + r//2)], fill=fill)
    # handle
    draw.line([int(cx), int(cy + r//2), int(cx), int(cy + r)], fill=fill, width=3)

def draw_icon_un(draw, cx, cy, size, fill):
    r = int(size * 0.5)
    # globe circle
    draw.ellipse([int(cx - r), int(cy - r), int(cx + r), int(cy + r)], outline=fill, width=2)
    # meridians
    draw.line([int(cx), int(cy - r), int(cx), int(cy + r)], fill=fill, width=2)
    draw.arc([int(cx - r), int(cy - r), int(cx + r), int(cy + r)], 0, 180, fill=fill, width=2)
    draw.arc([int(cx - r), int(cy - r), int(cx + r), int(cy + r)], 180, 360, fill=fill, width=2)
    # olive branches (simplified)
    draw.arc([int(cx - r - 4), int(cy - r), int(cx - 4), int(cy + r)], 90, 270, fill=fill, width=2)
    draw.arc([int(cx + 4), int(cy - r), int(cx + r + 4), int(cy + r)], 270, 450, fill=fill, width=2)

def draw_chip(draw, x, y, text, font, bg_color, padding_x=8, padding_y=4, radius=6):
    tw = draw.textlength(text, font=font)
    th = font.size
    w = int(tw) + 2 * padding_x
    h = th + 2 * padding_y
    # rounded rect via polygon approximation
    draw.rounded_rectangle([int(x), int(y), int(x + w), int(y + h)], radius=radius, fill=bg_color)
    draw.text((int(x + padding_x), int(y + padding_y)), text, font=font, fill=WHITE)
    return w, h

def draw_variant1(img, draw):
    # Simple single-column layout for variant 1
    draw.rectangle([0, 0, 1024, 1024], fill=PAPER)
    # Date banner
    draw.rectangle([0, 0, 1024, 120], fill=NAVY)
    f_big = get_font("bold", 48)
    draw.text((60, 30), "THURSDAY 3 DECEMBER 2026", font=f_big, fill=GOLD)
    # Stories stacked
    stories = [
        ("DIPLOMACY", NAVY, "Kim Jong Un arrives in Beijing for first state visit in 15 years",
         "Xi Jinping pledges stronger economic and diplomatic ties with North Korea.", draw_icon_train),
        ("BUSINESS", GOLD, "Warren Buffett dies at 96; world mourns legendary investor",
         "Berkshire Hathaway chairman leaves unmatched investing legacy.", draw_icon_handshake),
        ("MIGRATION", RED, "Hundreds feared dead as migrant boat capsizes off Mauritania",
         "Coast guard searches for survivors in Atlantic tragedy.", draw_icon_boat),
        ("DISASTER", RED, "Magnitude 7.5 quake strikes near Alaska's Aleutian Islands",
         "Tsunami warning issued for Pacific coast.", draw_icon_wave),
        ("POLITICS", NAVY, "US House passes bill to force release of Epstein files",
         "Legislation heads to President Trump's desk after Senate approval.", draw_icon_gavel),
        ("JUSTICE", TEAL, "UN finds reasonable grounds for Israeli war crimes in Lebanon",
         "Investigation cites crimes against humanity in 2024 conflict.", draw_icon_un),
    ]
    y = 150
    f_chip = get_font("bold", 14)
    f_head = get_font("bold", 22)
    f_sum = get_font("regular", 18)
    for cat, ccolor, head, summ, icon_fn in stories:
        draw_chip(draw, 60, y, cat, f_chip, ccolor)
        y += 30
        lines = wrap_text(draw, head, f_head, 900)
        draw_wrapped(draw, (60, y), lines[:2], f_head, INK)
        y += len(lines[:2]) * (f_head.size + 4) + 8
        s_lines = wrap_text(draw, summ, f_sum, 900)
        draw_wrapped(draw, (60, y), s_lines[:1], f_sum, INK)
        y += f_sum.size + 20
        icon_fn(draw, 900, y - 40, 40, ccolor)
        y += 30

def main():
    load_fonts()
    variant = sys.argv[1] if len(sys.argv) > 1 else "1"
    draw_func = globals().get(f"draw_variant{variant}")
    if not draw_func:
        print(f"Unknown variant: {variant}")
        sys.exit(1)
    img = Image.new("RGB", (1024, 1024), PAPER)
    draw = ImageDraw.Draw(img)
    draw_func(img, draw)
    fname = f"variant_{variant}.png"
    img.save(fname)
    print(f"wrote {fname} 1024x1024 bytes {img.tobytes().__len__()}")

import sys
from PIL import Image, ImageDraw, ImageFont

# Colors
PAPER = (0xF7, 0xF1, 0xE3)
INK = (0x14, 0x21, 0x3D)
ACCENT_RED = (0xC1, 0x27, 0x2D)
NAVY = (0x1B, 0x2A, 0x4A)
TEAL = (0x0E, 0x7C, 0x7B)
GOLD = (0xD9, 0xA4, 0x41)
WHITE = (0xFF, 0xFF, 0xFF)

FONT_BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REGULAR_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

_font_cache = {}

def load_fonts():
    global _font_cache
    _font_cache = {}

def get_font(weight, size):
    key = (weight, size)
    if key not in _font_cache:
        path = FONT_BOLD_PATH if weight == "bold" else FONT_REGULAR_PATH
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]

def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current = []
    for w in words:
        test = " ".join(current + [w])
        if draw.textlength(test, font=font) <= max_width:
            current.append(w)
        else:
            if current:
                lines.append(" ".join(current))
            current = [w]
    if current:
        lines.append(" ".join(current))
    return lines

def draw_wrapped(draw, xy, lines, font, fill, leading=4):
    x, y = xy
    line_h = font.getbbox("Ay")[3] - font.getbbox("Ay")[1]
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += line_h + leading

def draw_icon_train(draw, cx, cy, size, fill):
    r = size // 2
    draw.rectangle([cx - r, cy - r//2, cx + r, cy + r//2], fill=fill)
    draw.rectangle([cx - r//2, cy - r, cx + r//2, cy - r//2], fill=fill)
    for i in range(-1, 2):
        x = cx + i * (r//2)
        draw.ellipse([x - 4, cy + r//2 - 4, x + 4, cy + r//2 + 4], fill=INK)

def draw_icon_handshake(draw, cx, cy, size, fill):
    r = size // 2
    draw.ellipse([cx - r, cy - r//3, cx, cy + r//3], fill=fill)
    draw.ellipse([cx, cy - r//3, cx + r, cy + r//3], fill=fill)
    draw.line([cx - r, cy, cx + r, cy], fill=fill, width=3)

def draw_icon_boat(draw, cx, cy, size, fill):
    r = size // 2
    draw.polygon([(cx - r, cy), (cx + r, cy), (cx + r//2, cy + r//2), (cx - r//2, cy + r//2)], fill=fill)
    draw.line([cx, cy, cx, cy - r], fill=fill, width=2)
    draw.polygon([(cx, cy - r), (cx + r//2, cy - r//2), (cx, cy - r//2)], fill=fill)

def draw_icon_wave(draw, cx, cy, size, fill):
    r = size // 2
    for i in range(3):
        y = cy - r//2 + i * (r//2)
        draw.arc([cx - r, y, cx + r, y + r], 0, 180, fill=fill, width=2)

def draw_icon_gavel(draw, cx, cy, size, fill):
    r = size // 2
    draw.rectangle([cx - r//3, cy - r, cx + r//3, cy], fill=fill)
    draw.rectangle([cx - r, cy - r, cx + r, cy - r + 6], fill=fill)

def draw_icon_un(draw, cx, cy, size, fill):
    r = size // 2
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=fill, width=2)
    for angle in [0, 60, 120, 180, 240, 300]:
        import math
        x = cx + int((r-4) * math.cos(math.radians(angle)))
        y = cy + int((r-4) * math.sin(math.radians(angle)))
        draw.line([cx, cy, x, y], fill=fill, width=1)

def draw_chip(draw, x, y, text, font, bg_color, padding_x=8, padding_y=4, radius=6):
    tw = draw.textlength(text, font=font)
    th = font.getbbox(text)[3] - font.getbbox(text)[1]
    w = int(tw) + 2 * padding_x
    h = th + 2 * padding_y
    draw.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=bg_color)
    draw.text((x + padding_x, y + padding_y), text, font=font, fill=WHITE)
    return w, h

def draw_variant1(img, draw):
    pass

def draw_variant2(img, draw):
    W, H = 1024, 1024
    draw.rectangle([0, 0, W, H], fill=PAPER)
    
    load_fonts()
    title_font = get_font("bold", 36)
    date_font = get_font("bold", 28)
    chip_font = get_font("bold", 16)
    headline_font = get_font("bold", 22)
    summary_font = get_font("regular", 18)
    
    # Top date banner
    banner_h = 100
    draw.rectangle([0, 0, W, banner_h], fill=NAVY)
    date_text = "THURSDAY 3 DECEMBER 2026"
    tw = draw.textlength(date_text, font=date_font)
    draw.text((int((W - tw) / 2), 30), date_text, font=date_font, fill=WHITE)
    
    # Grid layout
    margin = 32
    gap = 24
    panel_w = int((W - 2 * margin - 2 * gap) / 3)
    panel_h = int((H - banner_h - 2 * margin - gap) / 2)
    
    stories = [
        {
            "category": "DIPLOMACY",
            "chip_color": ACCENT_RED,
            "headline": "Kim Jong Un arrives in Beijing by armoured train for first state visit to China in 15 years",
            "summary": "Xi Jinping welcomes North Korean leader, pledging stronger economic and diplomatic ties.",
            "icon": draw_icon_train,
            "icon_color": ACCENT_RED
        },
        {
            "category": "BUSINESS",
            "chip_color": GOLD,
            "headline": "Warren Buffett dies at 96; world mourns legendary investor and Berkshire Hathaway chairman",
            "summary": "Global leaders and investors pay tribute to the Oracle of Omaha.",
            "icon": draw_icon_handshake,
            "icon_color": GOLD
        },
        {
            "category": "MIGRATION",
            "chip_color": ACCENT_RED,
            "headline": "Hundreds feared dead after migrant boat capsizes off Mauritania coast",
            "summary": "Rescue operations underway in one of the deadliest Mediterranean crossing disasters.",
            "icon": draw_icon_boat,
            "icon_color": ACCENT_RED
        },
        {
            "category": "DISASTER",
            "chip_color": TEAL,
            "headline": "Magnitude 7.5 earthquake strikes near Alaska's Aleutian Islands",
            "summary": "Tsunami warning issued; coastal communities evacuate as aftershocks continue.",
            "icon": draw_icon_wave,
            "icon_color": TEAL
        },
        {
            "category": "POLITICS",
            "chip_color": NAVY,
            "headline": "US House approves bill to force release of more Epstein files",
            "summary": "Legislation heads to President Trump's desk after Senate passage.",
            "icon": draw_icon_gavel,
            "icon_color": NAVY
        },
        {
            "category": "INTERNATIONAL",
            "chip_color": ACCENT_RED,
            "headline": "UN finds reasonable grounds Israel may have committed war crimes in Lebanon",
            "summary": "Investigation cites crimes against humanity; calls for accountability.",
            "icon": draw_icon_un,
            "icon_color": ACCENT_RED
        },
    ]
    
    for idx, s in enumerate(stories):
        col = idx % 3
        row = idx // 3
        px = margin + col * (panel_w + gap)
        py = banner_h + margin + row * (panel_h + gap)
        
        # Panel background
        draw.rounded_rectangle([px, py, px + panel_w, py + panel_h], radius=12, fill=WHITE, outline=INK, width=1)
        
        # Chip
        chip_x = px + 16
        chip_y = py + 16
        draw_chip(draw, chip_x, chip_y, s["category"], chip_font, s["chip_color"])
        
        # Headline area
        hx = px + 16
        hy = chip_y + 36
        max_w = panel_w - 32
        hl_lines = wrap_text(draw, s["headline"], headline_font, max_w)
        hl_lines = hl_lines[:2]
        draw_wrapped(draw, (hx, hy), hl_lines, headline_font, INK, leading=4)
        
        # Summary
        line_h = headline_font.getbbox("Ay")[3] - headline_font.getbbox("Ay")[1]
        sy = hy + len(hl_lines) * (line_h + 4) + 8
        sum_lines = wrap_text(draw, s["summary"], summary_font, max_w)
        sum_lines = sum_lines[:1]
        draw_wrapped(draw, (hx, sy), sum_lines, summary_font, INK, leading=2)
        
        # Icon
        icon_size = 48
        icx = px + panel_w - 16 - icon_size // 2
        icy = py + panel_h - 16 - icon_size // 2
        s["icon"](draw, icx, icy, icon_size, s["icon_color"])

def draw_icon_barchart(draw, cx, cy, size, fill):
    """Three ascending vertical bars."""
    s = size
    bar_w = int(s * 0.2)
    gap = int(s * 0.08)
    base_y = int(cy + s * 0.3)
    heights = [int(s * 0.2), int(s * 0.4), int(s * 0.6)]
    start_x = int(cx - (3 * bar_w + 2 * gap) // 2)
    for i, h in enumerate(heights):
        x = int(start_x + i * (bar_w + gap))
        draw.rectangle([int(x), int(base_y - h), int(x + bar_w), int(base_y)], fill=fill)

def draw_variant3(img, draw):
    W, H = 1024, 1024
    PAPER = '#F7F1E3'
    INK = '#14213D'
    RED = '#C1272D'
    NAVY = '#1B2A4A'
    TEAL = '#0E7C7B'
    GOLD = '#D9A441'
    WHITE = '#FFFFFF'
    
    draw.rectangle([0, 0, W, H], fill=PAPER)
    
    load_fonts()
    title_font = get_font('bold', 48)
    date_font = get_font('bold', 28)
    head_font = get_font('bold', 26)
    body_font = get_font('regular', 20)
    chip_font = get_font('bold', 16)
    ticker_font = get_font('regular', 18)
    
    margin = int(W * 0.06)
    top = int(H * 0.06)
    
    draw.text((margin, top), 'THURSDAY 3 DECEMBER 2026', font=date_font, fill=NAVY)
    top += int(date_font.getbbox('A')[3] * 1.8)
    
    story1_headline = 'Kim Jong Un Arrives in Beijing by Armoured Train for Historic State Visit'
    story1_summary = 'North Korean leader meets Xi Jinping, pledging stronger economic and diplomatic ties in first China visit in 15 years'
    
    icon_size = 48
    draw_icon_train(draw, margin + icon_size // 2, top + icon_size // 2, icon_size, RED)
    
    headline_x = margin + icon_size + 16
    headline_w = W - headline_x - margin
    lines = wrap_text(draw, story1_headline, head_font, headline_w)
    draw_wrapped(draw, (headline_x, top), lines, head_font, INK, leading=6)
    top += len(lines) * (int(head_font.getbbox('A')[3]) + 6) + 12
    
    lines = wrap_text(draw, story1_summary, body_font, W - 2 * margin)
    draw_wrapped(draw, (margin, top), lines, body_font, INK, leading=4)
    top += len(lines) * (int(body_font.getbbox('A')[3]) + 4) + 24
    
    rule_y = top
    draw.line([(margin, rule_y), (W - margin, rule_y)], fill=RED, width=3)
    top = rule_y + 24
    
    stories = [
        ('WORLD', 'Warren Buffett Dies at 96', 'Berkshire Hathaway chairman and legendary investor passes away; global tributes pour in', NAVY, draw_icon_barchart),
        ('DISASTER', 'Migrant Boat Capsizes Off Mauritania', 'Hundreds feared dead after a migrant boat capsizes off the West African coast.', RED, draw_icon_boat),
        ('QUAKE', 'Magnitude 7.5 Strikes Near Aleutian Islands', 'Tsunami warning issued after powerful quake off Alaska coast', TEAL, draw_icon_wave),
        ('POLITICS', 'US House Passes Epstein Files Release Bill', 'Legislation heads to Trump desk after Senate approval', GOLD, draw_icon_gavel),
        ('UN', 'UN Finds Israel May Have Committed War Crimes in Lebanon', 'Investigation cites reasonable grounds for crimes against humanity', NAVY, draw_icon_un),
    ]
    
    row_h = 110
    chip_w = 100
    for i, (cat, headline, summary, color, icon_fn) in enumerate(stories):
        y = top + i * row_h
        
        draw_chip(draw, margin, y + 12, cat, chip_font, color)
        
        icon_fn(draw, margin + chip_w + 40, y + row_h // 2, 28, color)
        
        hx = margin + chip_w + 80
        hw = W - hx - margin
        lines = wrap_text(draw, headline, head_font, hw)
        draw_wrapped(draw, (hx, y + 8), lines, head_font, INK, leading=4)
        
        sy = y + 8 + len(lines) * (int(head_font.getbbox('A')[3]) + 4) + 4
        lines = wrap_text(draw, summary, body_font, hw)
        draw_wrapped(draw, (hx, sy), lines[:2], body_font, INK, leading=4)
    
    top += 5 * row_h + 24
    
    strip_h = 112
    draw.rectangle([0, top, W, top + strip_h], fill=NAVY)
    
    ticker1 = 'India Lok Sabha passes Delimitation Bill (363 votes, 850 seats, 33% women quota)  |  Michael Caine dies at 93'
    ticker2 = 'Messi Miami knocked out of MLS Cup playoffs  |  India-NZ Test series drawn  |  Brent crude above $96 on Hormuz tensions'
    
    ticker_w = W - 2 * margin
    lines1 = wrap_text(draw, ticker1, ticker_font, ticker_w)[:2]
    lines2 = wrap_text(draw, ticker2, ticker_font, ticker_w)[:2]
    draw_wrapped(draw, (margin, top + 12), lines1, ticker_font, WHITE, leading=4)
    line_h = int(ticker_font.getbbox('A')[3]) + 4
    draw_wrapped(draw, (margin, top + 12 + len(lines1) * line_h + 10), lines2, ticker_font, GOLD, leading=4)

    footer_font = get_font('regular', 16)
    footer_text = 'All stories first reported 3 December 2026'
    footer_w = draw.textlength(footer_text, font=footer_font)
    footer_x = (W - footer_w) // 2
    footer_y = top + strip_h + 16
    draw.text((footer_x, footer_y), footer_text, font=footer_font, fill=NAVY)

# __PART2__

def draw_variant4(img, draw):
    W, H = img.size
    # 1. Navy banner
    banner_h = 108
    draw.rectangle([0, 0, W, banner_h], fill=NAVY)
    font_banner = get_font('bold', 44)
    banner_text = "THURSDAY 3 DECEMBER 2026"
    tw, th = draw.textbbox((0, 0), banner_text, font=font_banner)[2:]
    draw.text(((W - tw) // 2, (banner_h - th) // 2), banner_text, font=font_banner, fill=GOLD)
    
    # 2. Hero section
    hero_top = banner_h
    hero_bottom = 430
    hero_h = hero_bottom - hero_top
    # Train icon
    icon_size = 110
    icon_x = 40
    icon_y = hero_top + (hero_h - icon_size) // 2
    draw_icon_train(draw, icon_x + icon_size // 2, icon_y + icon_size // 2, icon_size, RED)
    # Text area to the right of icon
    text_x = icon_x + icon_size + 20
    text_w = W - text_x - 40
    # Headline
    font_head = get_font('bold', 40)
    headline = "Kim Jong Un Arrives in Beijing"
    head_lines = wrap_text(draw, headline, font_head, text_w)[:2]
    draw_wrapped(draw, (text_x, hero_top + 20), head_lines, font_head, NAVY, leading=6)
    head_h = len(head_lines) * (font_head.getbbox("Ay")[3] - font_head.getbbox("Ay")[1] + 6)
    # Sub-headline
    font_sub = get_font('regular', 22)
    subhead = "First state visit to China in 15 years - meets Xi Jinping"
    sub_y = hero_top + 20 + head_h + 10
    sub_lines = wrap_text(draw, subhead, font_sub, text_w)[:2]
    draw_wrapped(draw, (text_x, sub_y), sub_lines, font_sub, NAVY, leading=4)
    # Thin red rule at y=430
    draw.line([(0, hero_bottom), (W, hero_bottom)], fill=RED, width=1)
    
    # 3. 2x2 grid
    grid_top = hero_bottom
    grid_bottom = 880
    grid_h = grid_bottom - grid_top
    gap = 20
    margin = 20
    panel_w = (W - 3 * gap - 2 * margin) // 2
    panel_h = (grid_h - 3 * gap) // 2
    panels = [
        {
            'chip': 'BUFFETT',
            'chip_bg': NAVY,
            'chip_fg': WHITE,
            'headline': 'Warren Buffett Dies at 96',
            'summary': 'Legendary investor and Berkshire Hathaway chairman passes away',
            'icon_func': draw_icon_barchart,
            'icon_color': NAVY,
        },
        {
            'chip': 'ALASKA QUAKE',
            'chip_bg': TEAL,
            'chip_fg': WHITE,
            'headline': 'Magnitude 7.5 Quake Hits Aleutian Islands',
            'summary': 'Tsunami warning issued for coastal communities',
            'icon_func': draw_icon_wave,
            'icon_color': TEAL,
        },
        {
            'chip': 'EPSTEIN BILL',
            'chip_bg': NAVY,
            'chip_fg': NAVY,
            'headline': 'US House Passes Epstein Files Release Bill',
            'summary': 'Legislation now heads to Trump for signature',
            'icon_func': draw_icon_gavel,
            'icon_color': GOLD,
        },
        {
            'chip': 'MAURITANIA BOAT',
            'chip_bg': RED,
            'chip_fg': WHITE,
            'headline': 'Migrant Boat Capsizes Off Mauritania',
            'summary': 'Hundreds feared dead in Atlantic tragedy',
            'icon_func': draw_icon_boat,
            'icon_color': RED,
        },
    ]
    font_chip = get_font('bold', 13)
    font_h2 = get_font('bold', 24)
    font_sum = get_font('regular', 17)
    icon_px = 56
    for idx, p in enumerate(panels):
        col = idx % 2
        row = idx // 2
        px = margin + col * (panel_w + gap)
        py = grid_top + row * (panel_h + gap)
        # Chip
        chip_w, chip_h = draw_chip(draw, px + 16, py + 16, p['chip'], font_chip, p['chip_bg'])
        # Headline
        hx = px + 16
        hy = py + 16 + chip_h + 8
        h2_lines = wrap_text(draw, p['headline'], font_h2, panel_w - 32)[:2]
        draw_wrapped(draw, (hx, hy), h2_lines, font_h2, INK, leading=4)
        head_h = len(h2_lines) * (font_h2.getbbox("Ay")[3] - font_h2.getbbox("Ay")[1] + 4)
        # Summary
        sy = hy + head_h + 6
        sum_lines = wrap_text(draw, p['summary'], font_sum, panel_w - 32)[:1]
        draw_wrapped(draw, (hx, sy), sum_lines, font_sum, INK, leading=4)
        # Icon bottom-right
        ix = px + panel_w - 16 - icon_px
        iy = py + panel_h - 16 - icon_px
        p['icon_func'](draw, ix + icon_px // 2, iy + icon_px // 2, icon_px, p['icon_color'])
    # Light divider lines
    # Vertical center line
    draw.line([(W // 2, grid_top), (W // 2, grid_bottom)], fill=INK, width=1)
    # Horizontal center line
    draw.line([(margin, grid_top + panel_h + gap // 2), (W - margin, grid_top + panel_h + gap // 2)], fill=INK, width=1)
    
    # 4. Navy ticker strip
    ticker_top = grid_bottom
    ticker_bottom = 980
    draw.rectangle([0, ticker_top, W, ticker_bottom], fill=NAVY)
    font_tick = get_font('regular', 18)
    line1 = "UN: Israel may have committed war crimes in Lebanon  |  India passes Delimitation Bill (363 votes)"
    line2 = "Michael Caine dies at 93  |  Messi Miami out of MLS Cup playoffs  |  Brent crude above $96"
    # Measure line heights
    _, l1h = draw.textbbox((0, 0), line1, font=font_tick)[2:]
    _, l2h = draw.textbbox((0, 0), line2, font=font_tick)[2:]
    total_h = l1h + l2h + 10
    start_y = ticker_top + (ticker_bottom - ticker_top - total_h) // 2
    draw.text((40, start_y), line1, font=font_tick, fill=WHITE)
    draw.text((40, start_y + l1h + 10), line2, font=font_tick, fill=GOLD)
    
    # 5. Footer
    footer_y = 988
    font_foot = get_font('regular', 16)
    footer_text = "All stories first reported 3 December 2026"
    fw, fh = draw.textbbox((0, 0), footer_text, font=font_foot)[2:]
    draw.text(((W - fw) // 2, footer_y - fh // 2), footer_text, font=font_foot, fill=NAVY)
# first main() call deferred: draw_variant5 is defined below; the calls at end of file run it
if False and __name__ == "__main__":
    main()
if __name__ == "__main__":
    def main():
        variant = sys.argv[1] if len(sys.argv) > 1 else "1"
        draw_fn = globals().get(f"draw_variant{variant}")
        if not draw_fn:
            print(f"Unknown variant: {variant}")
            sys.exit(1)
        img = Image.new("RGB", (1024, 1024), PAPER)
        draw = ImageDraw.Draw(img)
        draw_fn(img, draw)
        fname = f"variant_{variant}.png"
        img.save(fname)
        import os
        size = os.path.getsize(fname)
        print(f"wrote {fname} 1024x1024 bytes {size}")

def draw_variant2(img, draw):
    draw.rectangle([0, 0, 1024, 1024], fill=PAPER)
    # Date banner
    draw.rectangle([0, 0, 1024, 100], fill=NAVY)
    f_date = get_font("bold", 40)
    draw.text((int(1024/2 - draw.textlength("THURSDAY 3 DECEMBER 2026", font=f_date)/2), 30),
              "THURSDAY 3 DECEMBER 2026", font=f_date, fill=GOLD)
    # Grid 2x3
    stories = [
        ("DIPLOMACY", NAVY, "Kim Jong Un in Beijing",
         "First state visit to China in 15 years; Xi pledges stronger ties.", draw_icon_train),
        ("BUSINESS", GOLD, "Warren Buffett Dies at 96",
         "Berkshire Hathaway chairman leaves unmatched investing legacy.", draw_icon_handshake),
        ("MIGRATION", RED, "Migrant Boat Disaster off Mauritania",
         "Hundreds feared dead after capsizing in Atlantic.", draw_icon_boat),
        ("DISASTER", RED, "Magnitude 7.5 Quake off Alaska",
         "Tsunami warning issued for Aleutian Islands region.", draw_icon_wave),
        ("POLITICS", NAVY, "Epstein Files Bill Passes House",
         "Forces release of records; heads to President Trump's desk.", draw_icon_gavel),
        ("JUSTICE", TEAL, "UN: Israel War Crimes in Lebanon",
         "Investigation finds reasonable grounds for crimes against humanity.", draw_icon_un),
    ]
    f_chip = get_font("bold", 13)
    f_head = get_font("bold", 18)
    f_sum = get_font("regular", 15)
    panel_w = 1024 // 3
    panel_h = (1024 - 100) // 2
    pad = 20
    icon_size = 48
    for idx, (cat, ccolor, head, summ, icon_fn) in enumerate(stories):
        row = idx // 3
        col = idx % 3
        px = col * panel_w
        py = 100 + row * panel_h
        # Panel bg subtle line
        draw.rectangle([px, py, px + panel_w, py + panel_h], outline=(200,190,170), width=1)
        # Chip
        draw_chip(draw, px + pad, py + pad, cat, f_chip, ccolor)
        # Headline
        max_w = panel_w - 2 * pad
        h_lines = wrap_text(draw, head, f_head, max_w)
        draw_wrapped(draw, (px + pad, py + pad + 30), h_lines[:2], f_head, INK)
        # Summary
        y_sum = py + pad + 30 + len(h_lines[:2]) * (f_head.size + 4) + 8
        s_lines = wrap_text(draw, summ, f_sum, max_w)
        draw_wrapped(draw, (px + pad, y_sum), s_lines[:1], f_sum, INK)
        # Icon bottom-right
        icon_fn(draw, px + panel_w - pad - icon_size//2, py + panel_h - pad - icon_size//2,
                icon_size, ccolor)
# __PART2b__

def draw_variant6(img, draw):
    W, H = 1024, 1024
    # --- helpers ---
    def m(text, size, bold=False):
        return get_font("bold" if bold else "regular", size)
    def tw(text, font):
        return int(draw.textlength(text, font=font))
    def th(font):
        return int(font.getbbox('Ag')[3] - font.getbbox('Ag')[1])
    # --- 1. Masthead ---
    draw.rectangle([0, 0, W, 64], fill=NAVY)
    f32b = m('', 32, True)
    f14 = m('', 14, False)
    t1 = 'THURSDAY 3 DECEMBER 2026'
    t2 = '40 STORIES  |  12 REGIONS'
    draw.text((int((W - tw(t1, f32b)) / 2), 8), t1, font=f32b, fill=GOLD)
    draw.text((int((W - tw(t2, f14)) / 2), 44), t2, font=f14, fill=WHITE)
    # --- 2. Hero: Kyiv ---
    hero_top, hero_bottom = 64, 280
    sky_gradient(draw, 0, hero_top, W, 232, (10,16,40), (200,80,30))
    # two smoke plumes
    smoke_plume(draw, 200, 140, 232, 80, (120,120,120))
    smoke_plume(draw, 700, 140, 232, 80, (120,120,120))
    # building row silhouettes
    draw.ellipse([150, 190, 874, 232], fill=(255,120,30), outline=None)
    draw.ellipse([150, 190, 874, 232], fill=(255,120,30), outline=None)
    draw.ellipse([150, 190, 874, 232], fill=(255,120,30), outline=None)
    building_row(draw, 0, 232, [120, 90, 150, 100, 130, 110, 140, 90], [40, 60, 35, 55, 45, 65, 38, 50], INK, GOLD)
    # flames at two bases
    flames(draw, 180, 232, 40, RED)
    flames(draw, 680, 232, 40, RED)
    # low orange glow ellipse behind buildings
    # (glow moved above, before the buildings)
    # headline band
    draw.rectangle([0, 232, W, 280], fill=NAVY)
    f24b = m('', 24, True)
    f14b = m('', 14, False)
    h1 = 'Kyiv Hit by Deadly Drone Strikes'
    h2 = 'German embassy damaged — 8 killed in the capital'
    draw.text((int((W - tw(h1, f24b)) / 2), 236), h1, font=f24b, fill=WHITE)
    draw.text((int((W - tw(h2, f14b)) / 2), 262), h2, font=f14b, fill=GOLD)
    # --- 3. Twelve scene cards ---
    card_w, gap, margin = 250, 8, 8
    row_h = 189
    row_starts = [280, 469, 658]
    col_starts = [margin + i * (card_w + gap) for i in range(4)]
    # card data: (scene_drawer, chip_text, chip_colour, headline, summary)
    def scene_kim(draw, x, y, w, h):
        sky_gradient(draw, x, y, x+w, y+h, (10,16,40), (200,150,30))
        tiered_roof(draw, x+20, y+h-60, 60, 60, INK)
        tiered_roof(draw, x+w-80, y+h-60, 60, 60, INK)
        train_big(draw, x+40, y+h-90, x+w-40, y+h-50, RED, GOLD)
    def scene_space(draw, x, y, w, h):
        draw.rectangle([x, y, x+w, y+h], fill=(0,0,20))
        # stars
        for sx, sy in [(x+50,y+30),(x+180,y+20),(x+80,y+70),(x+200,y+60)]:
            draw.ellipse([sx, sy, sx+2, sy+2], fill=WHITE)
        satellite(draw, x+w//2, y+h//2, 30, GOLD)
        # thin white orbit ellipse
        draw.ellipse([x+40, y+40, x+w-40, y+h-40], outline=WHITE, width=1)
    def scene_shadow(draw, x, y, w, h):
        sea_col = (60,80,110)
        draw.rectangle([x, y, x+w, y+h], fill=sea_col)
        tanker_ship(draw, x+30, y+h-60, x+150, y+h-20, (50,50,50))
        # frigate silhouette behind
        draw.polygon([(x+180, y+h-40), (x+220, y+h-80), (x+220, y+h-40)], fill=(40,40,40))
        # tiny helicopter dot
        draw.ellipse([x+190, y+h-100, x+200, y+h-90], fill=WHITE)
    def scene_supreme(draw, x, y, w, h):
        sky_gradient(draw, x, y, x+w, y+h, (80,90,120), (140,150,180))
        capitol_dome(draw, x+w//2, y+h-30, 110, 55, (220,220,220))
    def scene_yen(draw, x, y, w, h):
        draw.rectangle([x, y, x+w, y+h], fill=(245,245,240))
        chart_down(draw, x+15, y+55, w-30, 6, RED)
        f28b = m('', 28, True)
        txt = 'YEN 160'
        draw.text((x + int((w - tw(txt, f28b))/2), y+62), txt, font=f28b, fill=RED)
    def scene_defence(draw, x, y, w, h):
        sky_gradient(draw, x, y, x+w, y+h, (10,16,40), (30,40,80))
        jet(draw, x+w//2, y+32, 60, GOLD)
        f28b = m('', 28, True)
        txt = '$1.5T'
        draw.text((x + int((w - tw(txt, f28b))/2), y+h-50), txt, font=f28b, fill=GOLD)
    def scene_slopaganda(draw, x, y, w, h):
        draw.rectangle([x, y, x+w, y+h], fill=(245,245,240))
        book_phone(draw, x+w//2, y+h//2, 80, INK)
    def scene_sensex(draw, x, y, w, h):
        draw.rectangle([x, y, x+w, y+h], fill=(245,245,240))
        chart_down(draw, x+15, y+55, w-30, 6, RED)
        f28b = m('', 28, True)
        txt = '-852'
        draw.text((x + int((w - tw(txt, f28b))/2), y+62), txt, font=f28b, fill=RED)
    cards = [
        (scene_kim, 'KIM IN BEIJING', NAVY, 'Kim Jong Un Arrives in Beijing', 'First state visit in 15 years'),
        (draw_buffett_scene, 'BUFFETT', NAVY, 'Warren Buffett Dies at 96', 'Berkshire Hathaway chairman'),
        (draw_alaska_scene, 'ALASKA QUAKE', TEAL, 'Magnitude 7.5 Quake Off Alaska', 'Tsunami warning issued'),
        (draw_epstein_scene, 'EPSTEIN BILL', NAVY, 'US House Passes Epstein Files Bill', 'Heads to Trump to sign'),
        (draw_mauritania_scene, 'MAURITANIA BOAT', RED, 'Migrant Boat Capsizes Off Mauritania', 'Hundreds feared dead'),
        (scene_space, 'SPACE WEAPON', NAVY, 'Pentagon: China Tested Space Weapon', 'Kinetic test confirmed'),
        (scene_shadow, 'SHADOW FLEET', TEAL, 'EU Boards Shadow-Fleet Tanker', 'Found flagless off Oman'),
        (scene_supreme, 'SUPREME COURT', NAVY, 'Supreme Court Split on AR-15 Bans', 'Barrett holds pivotal vote'),
        (scene_yen, 'YEN', RED, 'Yen Breaks 160 to the Dollar', 'Tokyo warns it may act'),
        (scene_defence, 'DEFENCE', NAVY, 'Trump Demands $1.5T Defence Budget', 'Largest US military ask'),
        (scene_slopaganda, 'WORD OF THE YEAR', GOLD, "Oxford Word of the Year: 'Slopaganda'", 'AI propaganda, usage up 1,300%'),
        (scene_sensex, 'SENSEX', RED, 'Sensex Falls 852 Points', 'Tata gives Air India Rs 11,500cr'),
    ]
    f12b = m('', 12, True)
    f16b = m('', 16, True)
    f12 = m('', 12, False)
    for idx, (scene_fn, chip_txt, chip_col, headline, summary) in enumerate(cards):
        row = idx // 4
        col = idx % 4
        cx = col_starts[col]
        cy = row_starts[row]
        # card outline
        draw.rectangle([cx, cy, cx+card_w, cy+row_h], outline=(200,200,200), width=1)
        # scene area
        scene_fn(draw, cx, cy, card_w, 100)
        # text band
        draw.rectangle([cx, cy+100, cx+card_w, cy+row_h], fill=PAPER)
        # thin top rule
        draw.line([cx, cy+100, cx+card_w, cy+100], fill=(200,200,200), width=1)
        # chip
        draw_chip(draw, cx+10, cy+106, chip_txt, f12b, chip_col)
        # headline wrapped to max 2 lines within width 230
        hw = 230
        wrapped = wrap_text(draw, headline, f16b, hw)
        # take at most 2 lines
        lines = wrapped[:2]
        y_line = cy + 130
        for line in lines:
            draw.text((cx+10, y_line), line, font=f16b, fill=INK)
            y_line += th(f16b) + 2
        # summary one line at y+168
        draw.text((cx+10, cy+172), summary, font=f12, fill=INK)
    # --- 4. Briefs strip ---
    brief_top = 848
    draw.rectangle([0, brief_top, W, H], fill=NAVY)
    f14b = m('', 14, True)
    f12 = m('', 12, False)
    draw.text((12, 854), 'MORE FROM 3 DECEMBER', font=f14b, fill=GOLD)
    briefs = [
        'SCHUMER — Survives leadership vote 38-12',
        'UN — Israel may have committed war crimes',
        'INDIA — Delimitation Bill passes, 363 votes',
        'CULTURE — Michael Caine dies at 93',
        "SPORT — Messi's Miami out of MLS playoffs",
        'CRICKET — India-New Zealand Test ends in draw',
        'OIL — Brent crude climbs above $96 a barrel',
        'OPERA — Orchestra member killed; shows suspended',
        'UK — Summons Russian diplomat over envoy attack',
        'NATO — Rubio warns Ukraine war could spread',
        'CANADA — AI cyberattack steals 125,000 files',
        'LA — Flash floods put 8m under warning',
        'S. AFRICA — 122 bodies in funeral fraud probe',
        'DUTCH — PM speaks on ASML export curbs',
        'UK — Summons Chinese ambassador',
        'ISRAEL — Eisenkot close to forming coalition',
        'CHILE — Judge frees French athletes',
        'PARAGUAY — Ex-first lady charged',
        "DESIGN — Pantone picks 'Aqua Splash' for 2027",
        'INDIA — UPSC launches AI-enabled website',
        'INDIA — Aravalli panel rejects 100m rule',
        "WORDS — Cambridge picks 'human' of the year",
        'NATO — Rutte: Kyiv must keep dialogue open',
        'POLAND — Pledges aid if NATO flank attacked',
        'UKRAINE — Hits Iskander plant; MiG-31 destroyed',
        'RUSSIA — Says it downed 852 Ukrainian drones',
        'MARKETS — Dollar index hits 21-month high',
    ]
    col_x = [12, 348, 684]
    col_w = 324
    line_h = 14
    start_y = 874
    for i, brief in enumerate(briefs):
        col = i % 3
        row = i // 3
        x = col_x[col]
        y = start_y + row * line_h
        # truncate if too wide
        text = brief
        while tw(text, f12) > col_w and len(text) > 3:
            text = text[:-1]
        if text != brief:
            text = text[:-3] + '…'
        draw.text((x, y), text, font=f12, fill=WHITE)
    # footer
    footer_y = 1006
    foot = 'All stories reported 3 December 2026'
    draw.text((int((W - tw(foot, f12)) / 2), footer_y), foot, font=f12, fill=GOLD)

def smoke_plume(draw, x, y_top, y_bot, w, fill):
    x = int(x); y_top = int(y_top); y_bot = int(y_bot); w = int(w)
    h = y_bot - y_top
    for i, (ww, yy) in enumerate([(w, y_top), (int(w*0.8), y_top + h//3), (int(w*0.6), y_top + 2*h//3)]):
        draw.ellipse([x - ww//2, yy, x + ww//2, yy + ww//2], fill=fill)
    pts = [(x, y_top), (x + int(w*0.1), y_top + h//3), (x - int(w*0.1), y_top + 2*h//3), (x, y_bot)]
    draw.line(pts, fill=fill, width=2)

def flames(draw, x0, y_base, w, fill):
    x0 = int(x0); y_base = int(y_base); w = int(w)
    heights = [int(w*0.9), int(w*1.3), int(w*0.8)]
    for i, h in enumerate(heights):
        x_left = x0 + i * (w // 2)
        tri = [(x_left, y_base), (x_left + w//3, y_base - h), (x_left + 2*w//3, y_base)]
        draw.polygon(tri, fill=fill if i % 2 == 0 else GOLD)

def satellite(draw, cx, cy, s, fill):
    cx = int(cx); cy = int(cy); s = int(s)
    body = [cx - s//2, cy - s//4, cx + s//2, cy + s//4]
    draw.rectangle(body, fill=fill)
    panel_h = s // 3
    draw.rectangle([cx - s - s//2, cy - panel_h//2, cx - s//2, cy + panel_h//2], fill=GOLD)
    draw.rectangle([cx + s//2, cy - panel_h//2, cx + s + s//2, cy + panel_h//2], fill=GOLD)
    draw.line([cx, cy, cx + s, cy - s//2], fill=fill, width=2)

def tanker_ship(draw, x0, y0, x1, y1, fill):
    x0 = int(x0); y0 = int(y0); x1 = int(x1); y1 = int(y1)
    hull = [(x0, y1), (x1, y1), (x1, y0 + (y1-y0)//3), (x0 + (x1-x0)//5, y0), (x0, y0)]
    draw.polygon(hull, fill=fill)
    deck = [x0 + (x1-x0)//10, y0, x1 - (x1-x0)//10, y0 + (y1-y0)//5]
    draw.rectangle(deck, fill=NAVY)
    funnel = [x0 + (x1-x0)//2 - 10, y0 - 20, x0 + (x1-x0)//2 + 10, y0]
    draw.rectangle(funnel, fill=RED)
    draw.line([x0 + (x1-x0)//2, y0 - 20, x0 + (x1-x0)//2, y0 - 40], fill=INK, width=2)

def chart_down(draw, x, y_base, w, n, fill):
    x = int(x); y_base = int(y_base); w = int(w); n = int(n)
    bar_w = max(1, w // (2 * n))
    max_h = min(w // 2, 50)
    tops = []
    for i in range(n):
        h = max_h - i * (max_h // max(1, n-1))
        bx = x + i * (bar_w + max(1, w // (4*n)))
        draw.rectangle([bx, y_base - h, bx + bar_w, y_base], fill=fill)
        tops.append((bx + bar_w//2, y_base - h))
    if len(tops) >= 2:
        draw.line(tops, fill=RED, width=2)

def jet(draw, cx, cy, s, fill):
    cx = int(cx); cy = int(cy); s = int(s)
    fuselage = [(cx - s//2, cy), (cx + s, cy - s//6), (cx + s, cy + s//6), (cx - s//2, cy)]
    draw.polygon(fuselage, fill=fill)
    wing_l = [(cx - s//4, cy), (cx - s, cy - s//2), (cx - s//2, cy)]
    wing_r = [(cx - s//4, cy), (cx - s, cy + s//2), (cx - s//2, cy)]
    draw.polygon(wing_l, fill=fill); draw.polygon(wing_r, fill=fill)
    tail = [(cx - s//2, cy), (cx - s//2 - s//3, cy - s//4), (cx - s//2 - s//3, cy + s//4)]
    draw.polygon(tail, fill=fill)

def book_phone(draw, cx, cy, s, fill):
    cx = int(cx); cy = int(cy); s = int(s)
    left = [(cx - s, cy - s//2), (cx, cy - s//3), (cx, cy + s//3), (cx - s, cy + s//2)]
    right = [(cx, cy - s//3), (cx + s, cy - s//2), (cx + s, cy + s//2), (cx, cy + s//3)]
    draw.polygon(left, fill=fill); draw.polygon(right, fill=WHITE)
    for i in range(3):
        yy = cy - s//3 + i * (s//4)
        draw.line([cx - s + 5, yy, cx - 5, yy], fill=INK, width=2)
        draw.line([cx + 5, yy, cx + s - 5, yy], fill=INK, width=2)
    px = cx + s//2; py = cy
    draw.rectangle([px, py - s//3, px + s//2, py + s//3], fill=NAVY)
    draw.line([px + 3, py - s//6, px + s//2 - 3, py - s//6 + 4], fill=TEAL, width=2)
    draw.line([px + 3, py, px + s//2 - 3, py + 4], fill=TEAL, width=2)

def building_row(draw, x0, base_y, widths, heights, fill, win):
    x0 = int(x0); base_y = int(base_y)
    x = x0
    for w, h in zip(widths, heights):
        w = int(w); h = int(h)
        draw.rectangle([x, base_y - h, x + w, base_y], fill=fill)
        draw.rectangle([x + 4, base_y - h + 4, x + 10, base_y - h + 10], fill=win)
        draw.rectangle([x + w - 10, base_y - h + 4, x + w - 4, base_y - h + 10], fill=win)
        x += w + 4


def draw_variant5(img, draw):
    W, H = 1024, 1024
    # 1. Masthead
    draw.rectangle([0, 0, W, 96], fill=NAVY)
    font_mast = get_font("bold", 40)
    mast_text = 'THURSDAY 3 DECEMBER 2026'
    tw, th = draw.textbbox((0, 0), mast_text, font=font_mast)[2:]
    draw.text((int((W - tw) / 2), int((96 - th) / 2)), mast_text, font=font_mast, fill=GOLD)
    
    # 2. Hero scene y 96-450
    sky_gradient(draw, 0, 96, 1024, 450, NAVY, (232, 155, 60))
    # sun disc
    draw.ellipse([int(760 - 52), int(330 - 52), int(760 + 52), int(330 + 52)], fill=RED)
    # hill ridge polygon
    hill_points = [(0, 395), (200, 360), (400, 380), (600, 365), (800, 390), (1024, 375), (1024, 450), (0, 450)]
    draw.polygon([(int(x), int(y)) for x, y in hill_points], fill=INK)
    # Beijing skyline: three tiered_roof pavilions + gate tower
    # pavilion 1
    tiered_roof(draw, 100, 300, 120, 120, INK)
    # pavilion 2
    tiered_roof(draw, 350, 320, 100, 100, INK)
    # pavilion 3
    tiered_roof(draw, 600, 310, 140, 110, INK)
    # gate tower: rectangle + tiered_roof on top
    gate_x, gate_y, gate_w, gate_h = 850, 300, 80, 120
    draw.rectangle([gate_x, gate_y, gate_x + gate_w, gate_y + gate_h], fill=INK)
    tiered_roof(draw, gate_x, gate_y - 30, gate_w, 30, INK)
    # viaduct deck band
    draw.rectangle([0, 425, W, 440], fill=INK)
    # train_big
    train_big(draw, 70, 395, 950, 428, RED, GOLD)
    # thin dark ground band
    draw.rectangle([0, 440, W, 450], fill=INK)
    
    # 3. Headline band y 450-540
    draw.rectangle([0, 450, W, 540], fill=NAVY)
    font_head = get_font("bold", 36)
    font_sub = get_font("regular", 19)
    headline = 'Kim Jong Un Arrives in Beijing'
    subhead = 'First state visit to China in 15 years - meets Xi Jinping'
    # center headline
    tw, th = draw.textbbox((0, 0), headline, font=font_head)[2:]
    draw.text((int((W - tw) / 2), 458), headline, font=font_head, fill=WHITE)
    # center subhead below headline
    tw2, th2 = draw.textbbox((0, 0), subhead, font=font_sub)[2:]
    draw.text((int((W - tw2) / 2), 502), subhead, font=font_sub, fill=GOLD)
    
    # 4. Four scene cards y 540-880
    card_w = 246
    gap = 8
    margin = 8
    card_xs = [margin + i * (card_w + gap) for i in range(4)]  # 8, 262, 516, 770
    card_y_scene_top = 540
    card_y_scene_bottom = 700
    card_y_text_top = 700
    card_y_text_bottom = 880
    
    # Card data
    cards = [
        {
            'id': 'BUFFETT',
            'chip_bg': NAVY,
            'headline': 'Warren Buffett Dies at 96',
            'summary': 'Legendary investor, Berkshire Hathaway chairman',
            'draw_scene': lambda d, x, y, w, h: draw_buffett_scene(d, x, y, w, h)
        },
        {
            'id': 'ALASKA QUAKE',
            'chip_bg': TEAL,
            'headline': 'Magnitude 7.5 Quake Hits Aleutian Islands',
            'summary': 'Tsunami warning issued for coastal communities',
            'draw_scene': lambda d, x, y, w, h: draw_alaska_scene(d, x, y, w, h)
        },
        {
            'id': 'EPSTEIN BILL',
            'chip_bg': NAVY,
            'headline': 'US House Passes Epstein Files Release Bill',
            'summary': 'Bill heads to Trump for signature',
            'draw_scene': lambda d, x, y, w, h: draw_epstein_scene(d, x, y, w, h)
        },
        {
            'id': 'MAURITANIA BOAT',
            'chip_bg': RED,
            'headline': 'Migrant Boat Capsizes Off Mauritania',
            'summary': 'Hundreds feared dead in Atlantic tragedy',
            'draw_scene': lambda d, x, y, w, h: draw_mauritania_scene(d, x, y, w, h)
        }
    ]
    
    font_chip = get_font("bold", 12)
    font_card_head = get_font("bold", 22)
    font_card_sum = get_font("regular", 15)
    
    for i, card in enumerate(cards):
        x = card_xs[i]
        # scene area
        card['draw_scene'](draw, x, card_y_scene_top, card_w, card_y_scene_bottom - card_y_scene_top)
        # text band background
        draw.rectangle([x, card_y_text_top, x + card_w, card_y_text_bottom], fill=PAPER)
        # thin top rule
        draw.line([x, card_y_text_top, x + card_w, card_y_text_top], fill=INK, width=1)
        # chip
        draw_chip(draw, int(x + 12), int(card_y_text_top + 12), card['id'], font_chip, card['chip_bg'])
        # headline wrapped max 3 lines within width 222
        max_head_w = 222
        # compute chip height to know where headline starts
        chip_tw, chip_th = draw.textbbox((0, 0), card['id'], font=font_chip)[2:]
        chip_h = chip_th + 8  # padding 4 top+bottom
        headline_y = int(card_y_text_top + 12 + chip_h + 8)
        # wrap headline
        lines = wrap_text(draw, card['headline'], font_card_head, max_head_w)
        if len(lines) > 3:
            lines = lines[:3]
        line_h = font_card_head.getbbox("Ay")[3] - font_card_head.getbbox("Ay")[1]
        for j, line in enumerate(lines):
            draw.text((int(x + 12), int(headline_y + j * (line_h + 4))), line, font=font_card_head, fill=INK)
        # summary one line below headline block
        summary_y = int(headline_y + len(lines) * (line_h + 4) + 8)
        sum_lines = wrap_text(draw, card['summary'], font_card_sum, max_head_w)[:2]
        draw_wrapped(draw, (int(x + 12), summary_y), sum_lines, font_card_sum, INK, leading=2)
        # thin light outline around whole card
        draw.rectangle([x, card_y_scene_top, x + card_w, card_y_text_bottom], outline=INK, width=1)
    
    # 5. Ticker y 880-980
    draw.rectangle([0, 880, W, 980], fill=NAVY)
    font_ticker = get_font("regular", 18)
    ticker1 = 'UN: Israel may have committed war crimes in Lebanon  |  India passes Delimitation Bill (363 votes)'
    ticker2 = 'Michael Caine dies at 93  |  Messi Miami out of MLS Cup playoffs  |  Brent crude above $96'
    # two lines centered vertically in 100px band
    tw1, th1 = draw.textbbox((0, 0), ticker1, font=font_ticker)[2:]
    tw2, th2 = draw.textbbox((0, 0), ticker2, font=font_ticker)[2:]
    total_h = th1 + th2 + 8
    start_y = int(880 + (100 - total_h) / 2)
    draw.text((int((W - tw1) / 2), start_y), ticker1, font=font_ticker, fill=WHITE)
    draw.text((int((W - tw2) / 2), start_y + th1 + 8), ticker2, font=font_ticker, fill=GOLD)
    
    # 6. Footer y 988
    font_footer = get_font("regular", 16)
    footer = 'All stories first reported 3 December 2026'
    twf, thf = draw.textbbox((0, 0), footer, font=font_footer)[2:]
    draw.text((int((W - twf) / 2), 988), footer, font=font_footer, fill=NAVY)

# Helper scene drawing functions for cards
def draw_buffett_scene(draw, x, y, w, h):
    # NAVY sky
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    # candlesticks GOLD rising
    candlesticks(draw, int(x + 20), int(y + h - 20), int(w - 40), 5, GOLD)
    # thin gold trend line
    draw.line([int(x + 10), int(y + h - 10), int(x + w - 10), int(y + 10)], fill=GOLD, width=1)

def draw_alaska_scene(draw, x, y, w, h):
    # dark TEAL sea
    draw.rectangle([x, y, x + w, y + h], fill=TEAL)
    # three white wave arcs
    for i in range(3):
        yy = int(y + h * (0.3 + i * 0.2))
        draw.arc([x, yy, x + w, yy + 30], 0, 180, fill=WHITE, width=2)
    # black crack zigzag across
    crack(draw, int(x + 10), int(y + h // 2), int(x + w - 10), int(y + h // 2), WHITE)

def draw_epstein_scene(draw, x, y, w, h):
    # dark blue sky
    draw.rectangle([x, y, x + w, y + h], fill=(0, 0, 80))
    # WHITE capitol_dome centered
    dome_w = int(w * 0.6)
    dome_h = int(h * 0.5)
    capitol_dome(draw, int(x + w // 2), int(y + h - 30), dome_w, dome_h, WHITE)
    # ground line
    draw.line([x, y + h, x + w, y + h], fill=INK, width=2)

def draw_mauritania_scene(draw, x, y, w, h):
    # sunset sky_gradient orange to RED
    sky_gradient(draw, x, y, x + w, y + h // 2, (230, 120, 40), RED)
    # dark sea lower half
    draw.rectangle([x, y + h//2, x + w, y + h], fill=INK)
    # dark boat silhouette: hull polygon + mast + red flag
    hull = [(x + 30, y + h - 30), (x + w - 30, y + h - 30), (x + w//2, y + h//2 + 20)]
    draw.polygon([(int(px), int(py)) for px, py in hull], fill=WHITE)
    # mast
    draw.line([x + w//2, y + h//2 + 20, x + w//2, y + h//2 - 30], fill=WHITE, width=3)
    # red flag
    draw.polygon([(x + w//2, y + h//2 - 30), (x + w//2 + 20, y + h//2 - 20), (x + w//2, y + h//2 - 10)], fill=RED)
    # two white wave lines
    draw.line([x, y + h//2 + 10, x + w, y + h//2 + 10], fill=WHITE, width=1)
    draw.line([x, y + h//2 + 30, x + w, y + h//2 + 30], fill=WHITE, width=1)


def sky_gradient(draw, x0, y0, x1, y1, top, bot, steps=28):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    h = y1 - y0
    if h <= 0:
        return
    for i in range(steps):
        yy0 = y0 + int(i * h / steps)
        yy1 = y0 + int((i + 1) * h / steps)
        r = int(top[0] + (bot[0] - top[0]) * i / (steps - 1))
        g = int(top[1] + (bot[1] - top[1]) * i / (steps - 1))
        b = int(top[2] + (bot[2] - top[2]) * i / (steps - 1))
        draw.rectangle([x0, yy0, x1, yy1], fill=(r, g, b))

def tiered_roof(draw, x, y, w, h, fill):
    x, y, w, h = int(x), int(y), int(w), int(h)
    # trapezoid: top edge 60% width, centered
    top_w = int(w * 0.6)
    left = x + (w - top_w) // 2
    right = left + top_w
    # polygon points: top-left, top-right, bottom-right, bottom-left
    draw.polygon([(left, y), (right, y), (x + w, y + h), (x, y + h)], fill=fill)
    # upturned eave triangles at bottom corners
    eave_h = int(h * 0.15)
    draw.polygon([(x, y + h), (x + int(w * 0.1), y + h - eave_h), (x + int(w * 0.2), y + h)], fill=fill)
    draw.polygon([(x + w, y + h), (x + w - int(w * 0.1), y + h - eave_h), (x + w - int(w * 0.2), y + h)], fill=fill)
    # ridge rectangle on top
    ridge_w = int(w * 0.15)
    ridge_h = int(h * 0.08)
    ridge_x = x + (w - ridge_w) // 2
    draw.rectangle([ridge_x, y - ridge_h, ridge_x + ridge_w, y], fill=fill)

def capitol_dome(draw, cx, base_y, w, h, fill):
    cx, base_y, w, h = int(cx), int(base_y), int(w), int(h)
    drum_h = int(h * 0.25)
    # drum rectangle
    draw.rectangle([cx - w // 2, base_y - drum_h, cx + w // 2, base_y], fill=fill)
    # semicircle dome on top of drum
    dome_top = base_y - drum_h - h
    draw.pieslice([cx - w // 2, dome_top, cx + w // 2, base_y - drum_h], 180, 360, fill=fill)
    # three columns under drum
    col_w = max(1, w // 10)
    col_h = drum_h
    for i in range(3):
        col_x = cx - w // 2 + (i + 1) * w // 4 - col_w // 2
        draw.rectangle([col_x, base_y, col_x + col_w, base_y + col_h], fill=fill)
    # flag pole + flag
    pole_x = cx
    pole_top = dome_top - int(h * 0.2)
    draw.line([(pole_x, dome_top), (pole_x, pole_top)], fill=INK, width=2)
    draw.rectangle([pole_x, pole_top - 6, pole_x + 10, pole_top], fill=RED)

def candlesticks(draw, x, y_base, w, n, fill):
    x, y_base, w, n = int(x), int(y_base), int(w), int(n)
    if n <= 0:
        return
    bar_w = max(1, w // (2 * n))
    base_h = int(h * 0.1) if 'h' in locals() else 20  # fallback, but we don't have h; use a default
    # We'll make height grow with i: base_h + i * step
    step = max(2, int(w / n / 2))
    for i in range(n):
        bar_x = x + i * (w // n) + (w // n - bar_w) // 2
        bar_h = base_h + i * step
        draw.rectangle([bar_x, y_base - bar_h, bar_x + bar_w, y_base], fill=fill)
        # wick
        draw.line([(bar_x + bar_w // 2, y_base - bar_h), (bar_x + bar_w // 2, y_base - bar_h - 4)], fill=INK, width=1)

def crack(draw, x0, y0, x1, y1, fill):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    segs = 6
    dx = (x1 - x0) / segs
    points = [(x0, y0)]
    for i in range(1, segs + 1):
        nx = x0 + int(i * dx)
        ny = y0 + (8 if i % 2 == 1 else -8)
        points.append((nx, ny))
    # ensure last point is exactly (x1, y1)
    points[-1] = (x1, y1)
    draw.line(points, fill=fill, width=3, joint="curve")

def train_big(draw, x0, y0, x1, y1, body, window):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    # body rectangle
    draw.rectangle([x0, y0, x1, y1], fill=body)
    # windows
    win_w = max(4, (x1 - x0) // 20)
    win_h = max(4, (y1 - y0) // 3)
    spacing = (x1 - x0) // 10
    for i in range(10):
        wx = x0 + i * spacing + spacing // 4
        wy = y0 + (y1 - y0 - win_h) // 2
        draw.rectangle([wx, wy, wx + win_w, wy + win_h], fill=window)
    # 4 wheels below body
    wheel_r = max(3, (y1 - y0) // 4)
    wheel_y = y1 + wheel_r
    for i in range(4):
        wx = x0 + (i + 1) * (x1 - x0) // 5
        draw.ellipse([wx - wheel_r, wheel_y - wheel_r, wx + wheel_r, wheel_y + wheel_r], fill=INK)
    # small headlight dot at the front (right end)
    beam_y = (y0 + y1) // 2
    draw.ellipse([x1 - 14, beam_y - 7, x1, beam_y + 7], fill=GOLD)


if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()
