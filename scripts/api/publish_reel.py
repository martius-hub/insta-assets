"""python3 publish_reel.py <video_url> caption.txt [--dry]  -> Reels 게시 (graph.facebook.com, 토큰 자동 주입).
--dry: 컨테이너만 만들고 처리 상태(FINISHED/ERROR)만 확인, 게시하지 않음.
요청 한도 오류 처리는 publish.py와 같다(목록 확인 후 confirmed_via list, 못 찾으면 exit 3)."""
import sys, json, time
sys.path.insert(0, "/workspace/work/insta/api")
from publish import post, get, find_in_list, RateLimit, IG
url = sys.argv[1]; cap = open(sys.argv[2], encoding="utf-8").read().strip(); dry = "--dry" in sys.argv
c = post(f"/{IG}/media", {"media_type": "REELS", "video_url": url, "caption": cap, "share_to_feed": "true"})["id"]
for _ in range(60):
    s = get(f"/{c}?fields=status_code,status")
    if s["status_code"] == "FINISHED": break
    if s["status_code"] in ("ERROR", "EXPIRED"): print("ERR container", json.dumps(s)); sys.exit(1)
    time.sleep(5)
else: print("ERR timeout"); sys.exit(1)
if dry: print("DRY_OK", c); sys.exit(0)
try:
    pid = post(f"/{IG}/media_publish", {"creation_id": c})["id"]
    m = get(f"/{pid}?fields=permalink,media_type")
    print(json.dumps({"permalink": m["permalink"], "media_type": m["media_type"]}))
except RateLimit as e:
    time.sleep(10); r = find_in_list(cap)
    if r: print(json.dumps(r, ensure_ascii=False))
    else: print("RATE_LIMIT_NOT_FOUND", str(e)[:300]); sys.exit(3)
