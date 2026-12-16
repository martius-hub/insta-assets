"""python3 reel_retry.py <art_dir>  -> 릴스 재시도 (10, 20, 30분 대기 후 각 1회). shell background=true로 실행하고 wait_for_subagents로 기다린다.
각 시도 전 목록에 같은 캡션 릴스가 있으면 그 퍼머링크를 출력하고 끝. 성공 시 state.json art_posted 해당 항목에 reel 추가."""
import sys, json, time, subprocess, os
sys.path.insert(0, "/workspace/work/insta/api")
from publish import find_in_list
d = sys.argv[1]; url = json.load(open(os.path.join(d, "reel_url.json")))[0]; capf = os.path.join(d, "reel_caption.txt")
cap = open(capf, encoding="utf-8").read().strip()
def save(link):
    sp = "/workspace/work/insta/state.json"; s = json.load(open(sp))
    no = json.load(open(os.path.join(d, "spec.json")))["no"]
    for a in s["art_posted"]:
        if a.get("no") == no: a["reel"] = link
    json.dump(s, open(sp, "w"), ensure_ascii=False, indent=1)
for i, wait in enumerate([600, 1200, 1800], 1):
    time.sleep(wait)
    r = find_in_list(cap)
    if r and "reel" in r.get("permalink", ""): print("ALREADY", r["permalink"]); save(r["permalink"]); sys.exit(0)
    if subprocess.run(["python3", "/workspace/work/insta/api/publish_reel.py", url, capf, "--dry"]).returncode != 0:
        print(f"TRY{i} dry fail"); continue
    p = subprocess.run(["python3", "/workspace/work/insta/api/publish_reel.py", url, capf], capture_output=True, text=True)
    out = (p.stdout or "").strip().splitlines()
    if p.returncode == 0 and out and "permalink" in out[-1]:
        link = json.loads(out[-1])["permalink"]; print("OK", i, link); save(link); sys.exit(0)
    print(f"TRY{i} fail", (p.stdout + p.stderr)[-300:])
print("GIVE_UP"); sys.exit(2)
