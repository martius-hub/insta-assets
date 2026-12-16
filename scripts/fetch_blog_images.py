"""python3 fetch_blog_images.py <logNo> <out_dir>  -> downloads images attached to esprecchiato blog post, prints JSON [{path,w,h}]
Naver postfiles need Referer blog.naver.com. Max width about 966px. Agent must view them and skip tables/text-heavy images."""
import sys, re, json, os, subprocess
from PIL import Image
no, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
html = subprocess.run(["curl","-s","-A","Mozilla/5.0",f"https://blog.naver.com/PostView.naver?blogId=esprecchiato&logNo={no}"],capture_output=True,text=True).stdout
urls = []
for u in re.findall(r'data-lazy-src="([^"]+)"', html):
    u = re.sub(r'\?type=.*$', '?type=w966', u)
    if 'postfiles' in u and u not in urls: urls.append(u)
src = "postview"
if not urls:
    # 2026-11-04: PostView returns 403 to sandbox. Fall back to RSS representative image (1 per post, cover background only).
    rss = subprocess.run(["curl","-s","-A","Mozilla/5.0","https://rss.blog.naver.com/esprecchiato.xml"],capture_output=True,text=True).stdout
    for item in re.findall(r"<item>(.*?)</item>", rss, re.S):
        if no in item:
            m = re.search(r'https://blogthumb\.pstatic\.net[^"<\s]+', item)
            if m:
                urls.append(re.sub(r"\?type=.*$", "?type=w966", m.group(0).replace("blogthumb.pstatic.net","postfiles.pstatic.net")))
                src = "rss_cover_only"
            break
res = []
for i, u in enumerate(urls, 1):
    raw = f"{out}/src_{no}_{i}"; subprocess.run(["curl","-s","-e","https://blog.naver.com/","-A","Mozilla/5.0",u,"-o",raw])
    try:
        im = Image.open(raw).convert("RGB"); p = f"{out}/src_{no}_{i}.jpg"; im.save(p, quality=95); os.remove(raw)
        res.append({"path": p, "w": im.width, "h": im.height, "source": src})
    except Exception: os.remove(raw)
print(json.dumps(res, ensure_ascii=False))
