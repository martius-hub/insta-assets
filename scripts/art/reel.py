"""그림 읽어주는 남자 릴스 생성기 (2026-11-07). python3 reel.py spec.json
같은 날 artcard.py에 쓴 spec을 그대로 쓴다. 출력: <out_dir>/<prefix>_reel.mp4 (1080x1920, 약 18~22초, 무음 트랙)
구성: 표지 디테일+hook 3초 / 작품 전체+제목 2.5초 / 디테일 앞 5장(heading만) 각 2.6초 / 마지막 안내 2.5초
spec에 reel_slides:[인덱스...]가 있으면 그 디테일들을 쓴다."""
import json, sys, os, subprocess, tempfile
exec(open('/workspace/work/insta/cardlib_head.py').read())
from PIL import ImageOps
RW, RH = 1080, 1920; ZW, ZH = 1188, 2112; FPS = 30
SERIES = "그림 읽어주는 남자"

def bg_layer(src, box, path):
    c = src.crop(tuple(box)) if box else src
    ImageOps.fit(c, (ZW, ZH), method=Image.LANCZOS).save(path, quality=92)

def whole_layer(src, path):
    canvas = Image.new("RGB", (ZW, ZH), NAVY); c = src.copy(); c.thumbnail((ZW - 160, ZH - 960), Image.LANCZOS)
    canvas.paste(c, ((ZW - c.width) // 2, 200 + (ZH - 960 - c.height) // 2)); canvas.save(path, quality=92)

def text_layer(path, top, main, sub=None, size=64):
    im = Image.new("RGBA", (RW, RH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(RH - 760, RH):  # bottom gradient
        a = int(220 * (y - (RH - 760)) / 760); d.line([(0, y), (RW, y)], fill=(20, 26, 44, a))
    y = RH - 560
    d.text((80, y), top, font=font("Pretendard-Bold.otf", 32), fill=GOLD); y += 64
    y = text_block(d, (80, y), main, font("NotoSerifKR-Bold.otf", size), WHITE, RW - 160, lh=1.32) + 20
    if sub: text_block(d, (80, y), sub, font("Pretendard-Regular.otf", 34), (220, 220, 228), RW - 160, lh=1.5)
    f = font("Pretendard-Regular.otf", 26); d.text((80, RH - 150), f"{SERIES}  ·  Martius", font=f, fill=(210, 210, 218))
    im.save(path)

def seg(tmp, n, bg, txt, dur, zoom_in=True):
    out = f"{tmp}/s{n:02d}.mp4"; frames = int(dur * FPS)
    z = f"1+0.08*on/{frames}" if zoom_in else f"1.08-0.08*on/{frames}"
    vf = (f"[0:v]scale={ZW}:{ZH},zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={RW}x{RH}:fps={FPS}[b];"
          f"[b][1:v]overlay=0:0,format=yuv420p[v]")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", bg, "-i", txt, "-filter_complex", vf, "-map", "[v]",
                        "-frames:v", str(frames), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-color_range", "tv", "-preset", "veryfast", "-crf", "20", "-r", str(FPS), out],
                       capture_output=True, text=True)
    if r.returncode: print(r.stderr); sys.exit(1)
    return out

def main(spec):
    src = Image.open(spec["image"]).convert("RGB"); tmp = tempfile.mkdtemp(); parts = []
    no = spec["no"]; tag = f"{SERIES} No.{no}"
    bg_layer(src, spec.get("cover_crop"), f"{tmp}/b0.jpg"); text_layer(f"{tmp}/t0.png", tag, spec.get("hook") or spec["title"])
    parts.append(seg(tmp, 0, f"{tmp}/b0.jpg", f"{tmp}/t0.png", 3.0))
    whole_layer(src, f"{tmp}/b1.jpg"); text_layer(f"{tmp}/t1.png", "오늘의 그림", spec["title"], spec["artist_line"], size=56)
    parts.append(seg(tmp, 1, f"{tmp}/b1.jpg", f"{tmp}/t1.png", 2.5, zoom_in=False))
    idx = spec.get("reel_slides") or list(range(min(5, len(spec["slides"]))))
    for k, i in enumerate(idx, start=2):
        s = spec["slides"][i]
        bg_layer(src, s["crop"], f"{tmp}/b{k}.jpg"); text_layer(f"{tmp}/t{k}.png", s["kicker"], s["heading"], size=60)
        parts.append(seg(tmp, k, f"{tmp}/b{k}.jpg", f"{tmp}/t{k}.png", 2.6, zoom_in=k % 2 == 0))
    k += 1
    text_layer(f"{tmp}/t{k}.png", "전체 이야기는", "피드의 카드에서\n이어서 읽어보세요", None, size=60)
    parts.append(seg(tmp, k, f"{tmp}/b1.jpg", f"{tmp}/t{k}.png", 2.5))
    lst = f"{tmp}/list.txt"; open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    out = os.path.join(spec["out_dir"], f"{spec['prefix']}_reel.mp4")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-f", "lavfi", "-i",
                        "anullsrc=r=44100:cl=stereo", "-shortest", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
                        "-movflags", "+faststart", out], capture_output=True, text=True)
    if r.returncode: print(r.stderr); sys.exit(1)
    print(out)

if __name__ == "__main__":
    main(json.load(open(sys.argv[1])))
