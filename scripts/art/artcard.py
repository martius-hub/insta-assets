"""그림 읽어주는 남자 캐러셀 생성기 v2 (2026-11-07). python3 artcard.py spec.json
spec 공통: out_dir, prefix, no, image(full path), title, artist_line, credit, ending,
  hook: 표지 질문 한 줄(그림 속 수상한 디테일), cover_crop:[x0,y0,x1,y1] 표지에 쓸 디테일(원본 좌표, 약 1.26:1)
  slides:[{crop:[x0,y0,x1,y1], kicker, heading, body, img?}]  (일반 회차 8장 권장)
구성: 01 표지(디테일+질문) / 02 작품 전체(제목·작가) / 03~ 디테일 / 마지막 오늘의 한 줄
비교 특집(일요일): image2, title2, artist_line2 를 더 넣는다. 02장이 두 작품 위아래 배치가 되고,
  slides[].img 에 "b"를 쓰면 두 번째 작품에서 크롭한다(기본 "a").
"""
import json, sys, os
exec(open('/workspace/work/insta/cardlib_head.py').read())
from PIL import ImageOps
SERIES = "그림 읽어주는 남자"
PAPER = (245, 241, 234); INK = (34, 34, 40)
PH = 760

def fit(im, box, size):
    c = im.crop(tuple(box)) if box else im
    return ImageOps.fit(c, size, method=Image.LANCZOS)

def contain(im, size, bg):
    c = im.copy(); c.thumbnail(size, Image.LANCZOS)
    canvas = Image.new("RGB", size, bg); canvas.paste(c, ((size[0]-c.width)//2, (size[1]-c.height)//2))
    return canvas

def footer(d, idx, total, dark=False):
    f = font("Pretendard-Regular.otf", 24); col = (200, 200, 210) if dark else GREY
    d.text((80, H - 80), f"{SERIES}  ·  Martius", font=f, fill=col)
    pg = f"{idx:02d} / {total:02d}"
    d.text((W - 80 - d.textlength(pg, font=f), H - 80), pg, font=f, fill=col)

def main(spec):
    srcs = {"a": Image.open(spec["image"]).convert("RGB")}
    cmp_mode = bool(spec.get("image2"))
    if cmp_mode: srcs["b"] = Image.open(spec["image2"]).convert("RGB")
    src = srcs["a"]; out = spec["out_dir"]; os.makedirs(out, exist_ok=True)
    total = len(spec["slides"]) + 3; files = []
    # 01 cover: detail + hook question
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    im.paste(fit(src, spec.get("cover_crop"), (W, 860)), (0, 0))
    y = 860 + 50
    tag = f"{SERIES}  No.{spec['no']}" + ("  ·  비교 특집" if cmp_mode else "")
    d.text((80, y), tag, font=font("Pretendard-Bold.otf", 28), fill=GOLD); y += 58
    y = text_block(d, (80, y), spec.get("hook") or spec["title"], font("NotoSerifKR-Bold.otf", 58), WHITE, W - 160, lh=1.32)
    if y > H - 110: print("OVERFLOW cover", y)
    footer(d, 1, total, dark=True); files.append(im)
    # 02 whole work(s)
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    if not cmp_mode:
        im.paste(contain(src, (W, 880), NAVY), (0, 0))
        y = 880 + 46
        y = text_block(d, (80, y), spec["title"], font("NotoSerifKR-Bold.otf", 60), WHITE, W - 160, lh=1.3) + 18
        d.rectangle([80, y, 150, y + 4], fill=GOLD); y += 30
        y = text_block(d, (80, y), spec["artist_line"], font("Pretendard-Regular.otf", 30), (215, 215, 222), W - 160, lh=1.5)
    else:
        y = 60
        for key, t, a in (("a", spec["title"], spec["artist_line"]), ("b", spec["title2"], spec["artist_line2"])):
            im.paste(contain(srcs[key], (W - 160, 430), NAVY), (80, y)); y += 445
            d.text((80, y), t, font=font("NotoSerifKR-Bold.otf", 36), fill=WHITE); y += 50
            d.text((80, y), a, font=font("Pretendard-Regular.otf", 24), fill=(215, 215, 222)); y += 60
    if y > H - 110: print("OVERFLOW whole", y)
    footer(d, 2, total, dark=True); files.append(im)
    # detail slides
    for i, s in enumerate(spec["slides"], start=3):
        im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
        im.paste(fit(srcs[s.get("img", "a")], s["crop"], (W, PH)), (0, 0))
        d.rectangle([0, PH, W, PH + 8], fill=NAVY)
        y = PH + 50
        d.text((80, y), s["kicker"], font=font("Pretendard-Bold.otf", 26), fill=GOLD); y += 50
        y = text_block(d, (80, y), s["heading"], font("NotoSerifKR-Bold.otf", 56), NAVY, W - 160, lh=1.3) + 22
        y = text_block(d, (80, y), s["body"], font("Pretendard-Regular.otf", 37), INK, W - 160, lh=1.6)
        if y > H - 110: print("OVERFLOW", i, y)
        footer(d, i, total); files.append(im)
    # ending
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    d.text((80, 200), "오늘의 한 줄", font=font("Pretendard-Bold.otf", 30), fill=GOLD)
    d.rectangle([80, 260, 150, 264], fill=GOLD)
    y = text_block(d, (80, 330), spec["ending"], font("NotoSerifKR-Bold.otf", 54), WHITE, W - 160, lh=1.7)
    y = max(y + 80, 900)
    y = text_block(d, (80, y), spec["credit"], font("Pretendard-Regular.otf", 26), (190, 190, 200), W - 160, lh=1.6)
    if y > H - 110: print("OVERFLOW ending", y)
    footer(d, total, total, dark=True); files.append(im)
    paths = []
    for n, im in enumerate(files, 1):
        p = os.path.join(out, f"{spec['prefix']}_{n:02d}.jpg"); im.save(p, quality=92); paths.append(p)
    sheet = Image.new("RGB", (4 * 360 + 50, ((len(paths) + 3) // 4) * 450 + 10), (230, 230, 230))
    for n, im in enumerate(files):
        sheet.paste(im.resize((360, 450)), (10 + (n % 4) * 370, 10 + (n // 4) * 450))
    sheet.save(os.path.join(out, f"{spec['prefix']}_sheet.jpg"), quality=85)
    print("\n".join(paths))

if __name__ == "__main__":
    main(json.load(open(sys.argv[1])))
