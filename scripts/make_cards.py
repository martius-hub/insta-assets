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


# ---------------- Card news (blog post) ----------------
def card_base(idx, total):
    im = Image.new("RGB", (W, H), IVORY)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 14], fill=NAVY)
    small = font("Pretendard-Bold.otf", 26)
    d.text((80, 70), "경제·금융 | 생각 보관소", font=small, fill=ORANGE)
    pg = f"{idx:02d} / {total:02d}"
    d.text((W - 80 - d.textlength(pg, font=small), 70), pg, font=small, fill=GREY)
    foot = font("Pretendard-Regular.otf", 24)
    d.text((80, H - 90), "Martius의 생각 보관소  ·  2026.11.2 기준", font=foot, fill=GREY)
    return im, d


def heading(d, y, text):
    hf = font("Pretendard-ExtraBold.otf", 64)
    y = text_block(d, (80, y), text, hf, NAVY, W - 160, lh=1.3)
    d.rectangle([80, y + 16, 180, y + 24], fill=ORANGE)
    return y + 80


def bullets(d, y, items, size=40, gap=44):
    lf = font("Pretendard-Bold.otf", size)
    bf = font("Pretendard-Regular.otf", size - 4)
    for label, body in items:
        d.text((80, y), "▶", font=font("Pretendard-Bold.otf", size - 10), fill=ORANGE)
        d.text((130, y - 4), label, font=lf, fill=NAVY)
        y += int(size * 1.5)
        y = text_block(d, (130, y), body, bf, (50, 55, 70), W - 210, lh=1.55)
        y += gap
    return y


def blog_cards():
    total = 7
    cards = []

    # 1 cover
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    d.text((80, 110), "경제·금융 | 생각 보관소", font=font("Pretendard-Bold.otf", 28), fill=(232, 160, 110))
    y = 330
    y = text_block(d, (80, y), "주식 판 돈,\n다음 날 받는다", font("Pretendard-ExtraBold.otf", 104), WHITE, W - 160, lh=1.25)
    d.rectangle([80, y + 30, 200, y + 40], fill=ORANGE)
    y += 100
    y = text_block(d, (80, y), "결제주기 T+2 → T+1\n54년 만의 개편, 언제부터 뭐가 달라질까", font("Pretendard-Regular.otf", 42), (220, 224, 235), W - 160, lh=1.5)
    big = font("Pretendard-ExtraBold.otf", 150)
    d.text((80, H - 330), "T+1", font=big, fill=(48, 62, 98))
    d.text((80, H - 110), "2026.11.2 증권 유관기관 로드맵 초안 기준 · 투자 권유 아님", font=font("Pretendard-Regular.otf", 24), fill=(160, 168, 190))
    cards.append(im)

    # 2 what is it
    im, d = card_base(2, total)
    y = heading(d, 170, "결제주기가 뭐예요?")
    y = text_block(d, (80, y), "주식은 체결되는 순간이 아니라, 체결일(T)로부터 정해진 영업일 뒤에 돈과 주식이 오가요.", font("Pretendard-Regular.otf", 40), (50, 55, 70), W - 160)
    y += 50
    # timeline boxes
    bx = font("Pretendard-Bold.otf", 38)
    for i, (lab, day, col) in enumerate([("월요일에 매도", "T", NAVY), ("지금 (T+2)", "수요일 입금", GREY), ("바뀌면 (T+1)", "화요일 입금", ORANGE)]):
        top = y + i * 170
        d.rounded_rectangle([80, top, W - 80, top + 140], radius=24, fill=WHITE, outline=col, width=4)
        d.text((120, top + 48), lab, font=bx, fill=NAVY)
        tw = d.textlength(day, font=bx)
        d.text((W - 120 - tw, top + 48), day, font=bx, fill=col)
    y += 3 * 170 + 30
    text_block(d, (80, y), "1972년 현행 제도 도입 뒤 54년 만의 개편이에요. (KBS)", font("Pretendard-Regular.otf", 32), GREY, W - 160)
    cards.append(im)

    # 3 key points
    im, d = card_base(3, total)
    y = heading(d, 170, "한눈에 보는 핵심")
    bullets(d, y, [
        ("무엇이", "주식·ETF·ETN 등의 결제주기가 T+2에서 T+1로 바뀌어요."),
        ("언제", "2028년 중 전환이 가능할 것으로 예상해요. 최종 시기는 금융당국·금융회사·외국인 투자자와 협의해 정해요."),
        ("지금은", "오늘부터 달라진 건 없어요. 지금도 T+2예요."),
    ])
    cards.append(im)

    # 4 schedule
    im, d = card_base(4, total)
    y = heading(d, 170, "추진 일정 (로드맵 초안)")
    steps = [("2027.10", "거래소·예탁결제원 청산결제 인프라 개선"),
             ("2028 1분기", "증권사 등 금융회사 전산 개발 완료"),
             ("최소 6개월", "통합 테스트"),
             ("2028년 중", "T+1 전환 가능")]
    lf = font("Pretendard-ExtraBold.otf", 40)
    bf = font("Pretendard-Regular.otf", 36)
    for i, (when, what) in enumerate(steps):
        top = y + i * 175
        col = ORANGE if i == 3 else NAVY
        d.ellipse([90, top + 8, 126, top + 44], fill=col)
        if i < 3:
            d.rectangle([105, top + 50, 111, top + 175], fill=(200, 196, 186))
        d.text((160, top), when, font=lf, fill=col)
        text_block(d, (160, top + 62), what, bf, (50, 55, 70), W - 240, lh=1.4)
    y += 4 * 175 + 10
    text_block(d, (80, y), "이미 T+1인 국채전문유통시장, 당일 결제인 일반채권시장은 그대로예요.", font("Pretendard-Regular.otf", 32), GREY, W - 160)
    cards.append(im)

    # 5 changes
    im, d = card_base(5, total)
    y = heading(d, 170, "투자자에게 달라지는 점")
    bullets(d, y, [
        ("판 돈", "대금을 하루 빨리 받아 다른 곳에 쓸 수 있어요."),
        ("산 돈", "주식을 산 투자자는 대금을 하루 일찍 내야 해요."),
        ("반대매매", "미수금을 못 갚았을 때 강제 처분 시점도 하루 앞당겨져요."),
        ("주문 정정", "잘못 체결된 매매를 바로잡을 시간이 하루 줄어요."),
    ], size=40, gap=30)
    cards.append(im)

    # 6 loan
    im, d = card_base(6, total)
    y = heading(d, 170, "시행 전에 먼저 나오는\n매도대금담보대출")
    y = text_block(d, (80, y), "매도 대금을 미리 빌려 쓰는 대출의 금리 부담을 낮추는 조치도 추진돼요.", font("Pretendard-Regular.otf", 40), (50, 55, 70), W - 160)
    y += 40
    bullets(d, y, [
        ("11월 2일", "미래에셋증권 먼저 출시 (KBS)"),
        ("11월 20일", "키움증권 출시 계획, 참여 증권사 순차 확대"),
        ("금리", "기존 7.5~10%를 5%대로 낮추는 방향 (머니스톰 보도)"),
    ], size=38, gap=26)
    d.text((80, H - 170), "대출이라 실제 이자와 조건은 증권사별로 확인하세요.", font=font("Pretendard-Regular.otf", 30), fill=ORANGE)
    cards.append(im)

    # 7 outro
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    d.text((80, 110), "07 / 07", font=font("Pretendard-Bold.otf", 26), fill=(160, 168, 190))
    y = 300
    y = text_block(d, (80, y), "앞으로 확인할 것", font("Pretendard-ExtraBold.otf", 76), WHITE, W - 160, lh=1.3)
    d.rectangle([80, y + 20, 200, y + 30], fill=ORANGE)
    y += 90
    y = text_block(d, (80, y), "최종 시행일이 확정되면 거래소 공지와 이용하는 증권사 안내로 달라지는 점을 확인하세요.\n\n미수·신용거래를 쓴다면 반대매매 시점이 하루 앞당겨지는 부분을 눈여겨보세요.", font("Pretendard-Regular.otf", 40), (220, 224, 235), W - 160)
    d.text((80, H - 260), "전체 글은 네이버 블로그 'Martius의 생각 보관소'", font=font("Pretendard-Bold.otf", 34), fill=(232, 160, 110))
    text_block(d, (80, H - 200), "출처: KBS, 연합뉴스, 머니투데이, 포쓰저널, 머니스톰 (2026.11.2 보도) · 제도 설명이며 투자 권유가 아니에요. 세부 내용은 협의 과정에서 바뀔 수 있어요.", font("Pretendard-Regular.otf", 24), (160, 168, 190), W - 160, lh=1.5)
    cards.append(im)

    for i, c in enumerate(cards, 1):
        c.save(f"{OUT}blog_{i:02d}.jpg", quality=92)


# ---------------- Essay carousel (Threads) ----------------
ESSAY_TITLE = "굳이 남기는 한 줄"
ESSAY = [
    "별점 하나짜리 리뷰에서 자주 보는 문장이 있다. \"한 입 먹고 바로 나왔습니다.\" 그 한 입의 사연이 다섯 문단에 걸쳐 적혀 있다. 가게를 나오는 데 걸린 시간보다 리뷰를 쓰는 데 걸린 시간이 몇 배는 길었을 것이다.",
    "안 맞으면 안 쓰면 되고 마음에 안 들면 지나가면 된다. 머리로는 다 아는 이야기다. 그런데 손가락은 자꾸 댓글 창으로 향한다. 남의 글 아래, 남의 가게 아래, 남의 선택 아래에 한마디를 얹고 나서야 자리를 뜬다.",
    "그 한마디는 상대를 겨누는 것 같지만 사실은 자기 쪽 저울을 맞추는 일에 가깝다. 별로라고 느끼는 순간 마음이 살짝 기운다. 내 눈이 이상한가, 다들 좋다는데 나만 못 알아보나.",
    "그냥 지나치면 그 기울기가 그대로 남는다. 그래서 상대를 깎아 높이를 맞춘다. 저쪽이 틀렸다고 적어 두는 순간 이쪽은 맞은 사람이 되니까.",
    "비난이 길수록 흔들림도 컸다는 뜻이다. 정말 아무렇지 않은 것 앞에서 사람은 말을 아낀다. 관심 없는 가게는 리뷰 없이 지나치고 관심 없는 사람의 글은 끝까지 읽지도 않는다.",
    "날 선 댓글 하나가 내 점수표처럼 느껴질 때가 있다. 들여다보면 쓴 사람이 자기 저울을 맞추느라 남기고 간 흔적이다.",
]
ESSAY_END = "그 식당 앞에는\n오늘도 줄이 길다."


def essay_cards():
    total = len(ESSAY) + 2
    serif = "NotoSerifKR.otf"
    serifb = "NotoSerifKR-Bold.otf"

    def frame(idx):
        im = Image.new("RGB", (W, H), CREAM)
        d = ImageDraw.Draw(im)
        d.rectangle([60, 60, W - 60, H - 60], outline=(222, 210, 186), width=2)
        sm = font("Pretendard-Regular.otf", 24)
        pg = f"{idx} / {total}"
        d.text((W - 110 - d.textlength(pg, font=sm), H - 120), pg, font=sm, fill=GOLD)
        d.text((110, H - 120), "Martius", font=font(serif, 26), fill=GOLD)
        return im, d

    # cover
    im, d = frame(1)
    d.text((110, 160), "ESSAY", font=font("Pretendard-Bold.otf", 26), fill=GOLD)
    tf = font(serifb, 92)
    y = 520
    for line in ["굳이 남기는", "한 줄"]:
        d.text((110, y), line, font=tf, fill=NAVY)
        y += 130
    d.rectangle([110, y + 30, 170, y + 34], fill=GOLD)
    d.text((110, y + 70), "별점 하나짜리 리뷰에 관하여", font=font(serif, 36), fill=(90, 96, 112))
    im.save(f"{OUT}essay_01.jpg", quality=92)

    bf = font(serif, 44)
    for i, para in enumerate(ESSAY, 2):
        im, d = frame(i)
        lines = wrap(d, para, bf, W - 260)
        lh = int(44 * 1.85)
        block_h = len(lines) * lh
        y = (H - block_h) // 2 - 20
        d.text((110, y - 110), "“", font=font(serifb, 90), fill=(222, 205, 170))
        for line in lines:
            d.text((130, y), line, font=bf, fill=NAVY)
            y += lh
        im.save(f"{OUT}essay_{i:02d}.jpg", quality=92)

    # ending
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    d.rectangle([60, 60, W - 60, H - 60], outline=(70, 82, 112), width=2)
    ef = font(serifb, 64)
    lines = ESSAY_END.split("\n")
    y = H // 2 - 110
    for line in lines:
        d.text((130, y), line, font=ef, fill=CREAM)
        y += 100
    d.rectangle([130, y + 30, 190, y + 34], fill=GOLD)
    sm = font("Pretendard-Regular.otf", 24)
    d.text((110, H - 120), "Martius", font=font(serif, 26), fill=GOLD)
    pg = f"{total} / {total}"
    d.text((W - 110 - d.textlength(pg, font=sm), H - 120), pg, font=sm, fill=GOLD)
    im.save(f"{OUT}essay_{total:02d}.jpg", quality=92)


blog_cards()
essay_cards()

# contact sheets for review
def sheet(prefix, n, name, cols=4):
    th_w, th_h = 360, 450
    rows = (n + cols - 1) // cols
    s = Image.new("RGB", (cols * th_w + (cols + 1) * 20, rows * th_h + (rows + 1) * 20), (200, 200, 200))
    for i in range(n):
        im = Image.open(f"{OUT}{prefix}_{i+1:02d}.jpg").resize((th_w, th_h))
        r, c = divmod(i, cols)
        s.paste(im, (20 + c * (th_w + 20), 20 + r * (th_h + 20)))
    s.save(f"{OUT}{name}.jpg", quality=88)

sheet("blog", 7, "sheet_blog")
sheet("essay", 8, "sheet_essay")
print("ok")
