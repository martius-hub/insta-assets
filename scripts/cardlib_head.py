from PIL import Image, ImageDraw, ImageFont
import os

W, H = 1080, 1350
F = "/workspace/work/insta/fonts/"
OUT = "/workspace/work/insta/out/"
os.makedirs(OUT, exist_ok=True)

IVORY = (247, 242, 232)
CREAM = (243, 236, 222)
NAVY = (27, 38, 66)
ORANGE = (196, 92, 38)
GOLD = (176, 141, 87)
GREY = (110, 112, 120)
WHITE = (255, 255, 255)


def font(name, size):
    return ImageFont.truetype(F + name, size)


def wrap(draw, text, fnt, maxw):
    """Word-based wrap, falling back to char wrap for long words."""
    lines = []
    for para in text.split("\n"):
        if para == "":
            lines.append("")
            continue
        words = para.split(" ")
        cur = ""
        for w in words:
            test = (cur + " " + w).strip()
            if draw.textlength(test, font=fnt) <= maxw:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                if draw.textlength(w, font=fnt) <= maxw:
                    cur = w
                else:
                    cur = ""
                    for ch in w:
                        if draw.textlength(cur + ch, font=fnt) <= maxw:
                            cur += ch
                        else:
                            lines.append(cur)
                            cur = ch
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, maxw, lh=1.6):
    x, y = xy
    size = fnt.size
    for line in wrap(draw, text, fnt, maxw):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += int(size * lh)
    return y


