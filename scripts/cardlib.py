"""Generic generator. Usage: python3 cardlib.py spec.json  -> writes images to spec['out_dir']
spec = {"kind":"blog"|"essay", "prefix":"b_224461253862", "out_dir":"...", ...}
blog spec: category, date_label("2026.11.2 기준"), cover:{title, subtitle, keyword, foot},
           cards:[{type:"bullets", heading, intro?, items:[[label, body],...], note?}
                  {type:"steps", heading, steps:[[when, what],...], note?}],
           outro:{heading, body, sources}
           photos (optional): {"photos":[{"path":..., "credit":"사진: 넷플릭스"}], cover:{...,"photo":0}, card:{...,"photo":1}}
             cover photo = darkened full background; card photo = top band (PH px), text below, so keep 2 items on photo cards
essay spec: title_lines:[..], subtitle (optional, "" for none), paragraphs:[..], ending
"""
import json, sys, os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cardlib_head.py')).read())

PH = 560
def _fit(path, w, h):
    from PIL import ImageOps
    return ImageOps.fit(Image.open(path).convert("RGB"), (w, h), method=Image.LANCZOS)

def _credit(d, x_right, y, text):
    if not text: return
    f = font("Pretendard-Regular.otf", 22); tw = d.textlength(text, font=f)
    d.rectangle([x_right - tw - 24, y - 6, x_right, y + 30], fill=(20, 24, 36))
    d.text((x_right - tw - 12, y), text, font=f, fill=(230, 230, 235))

def _base(idx,total,cat,date_label,photo=None):
    im = Image.new("RGB", (W, H), IVORY); d = ImageDraw.Draw(im)
    small = font("Pretendard-Bold.otf", 26); pg = f"{idx:02d} / {total:02d}"
    if photo:
        im.paste(_fit(photo["path"], W, PH), (0, 0))
        band = Image.new("RGB", (W, 130), (15, 20, 35)); im.paste(Image.blend(im.crop((0,0,W,130)), band, 0.55), (0, 0))
        d.text((80, 70), f"{cat} | 생각 보관소", font=small, fill=(240, 180, 130))
        d.text((W - 80 - d.textlength(pg, font=small), 70), pg, font=small, fill=(230, 230, 235))
        d.rectangle([0, PH, W, PH + 10], fill=NAVY)
        _credit(d, W - 20, PH - 46, photo.get("credit", ""))
    else:
        d.rectangle([0, 0, W, 14], fill=NAVY)
        d.text((80, 70), f"{cat} | 생각 보관소", font=small, fill=ORANGE)
        d.text((W - 80 - d.textlength(pg, font=small), 70), pg, font=small, fill=GREY)
    d.text((80, H - 90), f"Martius의 생각 보관소  ·  {date_label}", font=font("Pretendard-Regular.otf", 24), fill=GREY)
    return im, d

def _heading(d, y, text):
    y = text_block(d, (80, y), text, font("Pretendard-ExtraBold.otf", 64), NAVY, W - 160, lh=1.3)
    d.rectangle([80, y + 16, 180, y + 24], fill=ORANGE); return y + 80

def _bullets(d, y, items, size=40, gap=40):
    lf = font("Pretendard-Bold.otf", size); bf = font("Pretendard-Regular.otf", size - 4)
    for label, body in items:
        d.text((80, y), "▶", font=font("Pretendard-Bold.otf", size - 10), fill=ORANGE)
        d.text((130, y - 4), label, font=lf, fill=NAVY); y += int(size * 1.5)
        y = text_block(d, (130, y), body, bf, (50, 55, 70), W - 210, lh=1.55); y += gap
    return y

def blog(spec):
    out=spec["out_dir"]; os.makedirs(out,exist_ok=True); p=spec["prefix"]
    cat=spec["category"]; dl=spec["date_label"]; cards=spec["cards"]; total=len(cards)+2
    imgs=[]; photos=spec.get("photos",[])
    c=spec["cover"]; im=Image.new("RGB",(W,H),NAVY)
    if c.get("photo") is not None and photos:
        ph=photos[c["photo"]]; im=Image.blend(_fit(ph["path"],W,H),Image.new("RGB",(W,H),NAVY),0.72)
    d=ImageDraw.Draw(im)
    if c.get("photo") is not None and photos: _credit(d,W-20,H-60,photos[c["photo"]].get("credit",""))
    d.text((80,110),f"{cat} | 생각 보관소",font=font("Pretendard-Bold.otf",28),fill=(232,160,110))
    y=text_block(d,(80,330),c["title"],font("Pretendard-ExtraBold.otf",96),WHITE,W-160,lh=1.25)
    d.rectangle([80,y+30,200,y+40],fill=ORANGE); y+=100
    text_block(d,(80,y),c["subtitle"],font("Pretendard-Regular.otf",42),(220,224,235),W-160,lh=1.5)
    if c.get("keyword"): d.text((80,H-330),c["keyword"],font=font("Pretendard-ExtraBold.otf",150),fill=(48,62,98))
    d.text((80,H-110),c["foot"],font=font("Pretendard-Regular.otf",24),fill=(160,168,190)); imgs.append(im)
    for i,card in enumerate(cards,2):
        ph=photos[card["photo"]] if card.get("photo") is not None and photos else None
        im,d=_base(i,total,cat,dl,ph); y=_heading(d,PH+60 if ph else 170,card["heading"])
        if card.get("intro"):
            y=text_block(d,(80,y),card["intro"],font("Pretendard-Regular.otf",40),(50,55,70),W-160)+40
        if card["type"]=="steps":
            lf=font("Pretendard-ExtraBold.otf",40); bf=font("Pretendard-Regular.otf",36); n=len(card["steps"])
            for k,(when,what) in enumerate(card["steps"]):
                top=y+k*175; col=ORANGE if k==n-1 else NAVY
                d.ellipse([90,top+8,126,top+44],fill=col)
                if k<n-1: d.rectangle([105,top+50,111,top+175],fill=(200,196,186))
                d.text((160,top),when,font=lf,fill=col)
                text_block(d,(160,top+62),what,bf,(50,55,70),W-240,lh=1.4)
            y+=n*175+10
        else:
            y=_bullets(d,y,card["items"],size=card.get("size",40),gap=card.get("gap",36))
        if card.get("note"):
            text_block(d,(80,max(y,H-260)),card["note"],font("Pretendard-Regular.otf",30),GREY,W-160)
        imgs.append(im)
    o=spec["outro"]; im=Image.new("RGB",(W,H),NAVY); d=ImageDraw.Draw(im)
    d.text((80,110),f"{total:02d} / {total:02d}",font=font("Pretendard-Bold.otf",26),fill=(160,168,190))
    y=text_block(d,(80,300),o["heading"],font("Pretendard-ExtraBold.otf",76),WHITE,W-160,lh=1.3)
    d.rectangle([80,y+20,200,y+30],fill=ORANGE); y+=90
    text_block(d,(80,y),o["body"],font("Pretendard-Regular.otf",40),(220,224,235),W-160)
    d.text((80,H-260),"전체 글은 네이버 블로그 'Martius의 생각 보관소'",font=font("Pretendard-Bold.otf",34),fill=(232,160,110))
    text_block(d,(80,H-200),o["sources"],font("Pretendard-Regular.otf",24),(160,168,190),W-160,lh=1.5); imgs.append(im)
    paths=[]
    for i,im in enumerate(imgs,1):
        f=f"{out}/{p}_{i:02d}.jpg"; im.save(f,quality=92); paths.append(f)
    return paths

def essay(spec):
    out=spec["out_dir"]; os.makedirs(out,exist_ok=True); p=spec["prefix"]
    paras=spec["paragraphs"]; total=len(paras)+2; serif="NotoSerifKR.otf"; serifb="NotoSerifKR-Bold.otf"
    def frame(idx):
        im=Image.new("RGB",(W,H),CREAM); d=ImageDraw.Draw(im)
        d.rectangle([60,60,W-60,H-60],outline=(222,210,186),width=2)
        sm=font("Pretendard-Regular.otf",24); pg=f"{idx} / {total}"
        d.text((W-110-d.textlength(pg,font=sm),H-120),pg,font=sm,fill=GOLD)
        d.text((110,H-120),"Martius",font=font(serif,26),fill=GOLD); return im,d
    paths=[]
    im,d=frame(1); d.text((110,160),"ESSAY",font=font("Pretendard-Bold.otf",26),fill=GOLD)
    y=520
    for line in spec["title_lines"]:
        d.text((110,y),line,font=font(serifb,92),fill=NAVY); y+=130
    d.rectangle([110,y+30,170,y+34],fill=GOLD)
    if spec.get("subtitle"): d.text((110,y+70),spec["subtitle"],font=font(serif,36),fill=(90,96,112))
    f=f"{out}/{p}_01.jpg"; im.save(f,quality=92); paths.append(f)
    bf=font(serif,44)
    for i,para in enumerate(paras,2):
        im,d=frame(i); lines=wrap(d,para,bf,W-260); lh=int(44*1.85)
        y=(H-len(lines)*lh)//2-20
        d.text((110,y-110),"\u201c",font=font(serifb,90),fill=(222,205,170))
        for line in lines: d.text((130,y),line,font=bf,fill=NAVY); y+=lh
        f=f"{out}/{p}_{i:02d}.jpg"; im.save(f,quality=92); paths.append(f)
    im=Image.new("RGB",(W,H),NAVY); d=ImageDraw.Draw(im)
    d.rectangle([60,60,W-60,H-60],outline=(70,82,112),width=2)
    lines=wrap(d,spec["ending"],font(serifb,64),W-260); y=H//2-110
    for line in lines: d.text((130,y),line,font=font(serifb,64),fill=CREAM); y+=100
    d.rectangle([130,y+30,190,y+34],fill=GOLD)
    sm=font("Pretendard-Regular.otf",24); d.text((110,H-120),"Martius",font=font(serif,26),fill=GOLD)
    pg=f"{total} / {total}"; d.text((W-110-d.textlength(pg,font=sm),H-120),pg,font=sm,fill=GOLD)
    f=f"{out}/{p}_{total:02d}.jpg"; im.save(f,quality=92); paths.append(f)
    return paths

def sheet(paths, dest, cols=4):
    tw,th=360,450; n=len(paths); rows=(n+cols-1)//cols
    s=Image.new("RGB",(cols*tw+(cols+1)*20,rows*th+(rows+1)*20),(200,200,200))
    for i,pth in enumerate(paths):
        r,c=divmod(i,cols); s.paste(Image.open(pth).resize((tw,th)),(20+c*(tw+20),20+r*(th+20)))
    s.save(dest,quality=88)

if __name__=="__main__":
    spec=json.load(open(sys.argv[1],encoding="utf-8"))
    paths=blog(spec) if spec["kind"]=="blog" else essay(spec)
    sheet(paths, os.path.join(spec["out_dir"], spec["prefix"]+"_sheet.jpg"))
    print(json.dumps(paths))
