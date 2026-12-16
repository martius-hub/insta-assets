#!/usr/bin/env python3
"""게시 작업 사전 점검. 런북을 읽기 전에 먼저 실행한다.
출력 한 줄 + 종료 코드:
  0 NEW blog=[...] threads=[...]  -> 새 원천 있음. RUNBOOK.md를 읽고 진행
  1 NONE                          -> 새 원천 없음. 아무 메시지 없이 끝냄
  4 TOKEN_INVALID <내용>          -> RUNBOOK.md 0단계 처리(중단, report_wall, 한 번만 알림)
  5 TOKEN_CHECK_FAILED <내용>      -> 네트워크 등 일시 오류. RUNBOOK.md 읽고 평소대로 진행
스레드 목록을 못 읽으면 threads=? 로 표시하고 0으로 끝낸다(런북에서 처리)."""
import json, re, subprocess, sys, datetime, email.utils, os
D = os.path.dirname(os.path.abspath(__file__))
K = datetime.timezone(datetime.timedelta(hours=9))
st = json.load(open(os.path.join(D, "state.json")))

def sh(args):
    return subprocess.run(args, capture_output=True, text=True, timeout=60).stdout

def parse_kst(s):
    try:
        d = datetime.datetime.fromisoformat(s)
        return d if d.tzinfo else d.replace(tzinfo=K)
    except Exception: pass
    m = re.search(r"(\d{4}-\d{2}-\d{2}) (\d{1,2}):(\d{2}) (AM|PM)", s or "")
    if not m: return None
    h = int(m.group(2)) % 12 + (12 if m.group(4) == "PM" else 0)
    return datetime.datetime.fromisoformat(f"{m.group(1)} {h:02d}:{m.group(3)}").replace(tzinfo=K)

# 0. 토큰
try:
    r = json.loads(sh(["curl", "-sg", "https://graph.facebook.com/v23.0/17841479832230901?fields=username"]) or "{}")
    if "error" in r:
        e = r["error"]
        if e.get("code") == 190 or e.get("type") == "OAuthException" and e.get("code") in (102, 190):
            print("TOKEN_INVALID", json.dumps(e, ensure_ascii=False)); sys.exit(4)
        print("TOKEN_CHECK_FAILED", json.dumps(e, ensure_ascii=False)); sys.exit(5)
    if r.get("username") is None:
        print("TOKEN_CHECK_FAILED empty"); sys.exit(5)
except Exception as ex:
    print("TOKEN_CHECK_FAILED", ex); sys.exit(5)

# 1. 블로그 (2026-11-07 사용자 결정으로 블로그 카드뉴스 중단. BLOG=True로 되돌리면 다시 확인)
BLOG = False
blog_new = []
cut = parse_kst(st.get("blog_cutoff"))
done = set(st.get("blog_posted", [])) | set(st.get("blog_skipped", []))
rss = sh(["curl", "-sL", "https://rss.blog.naver.com/esprecchiato.xml"]) if BLOG else ""
for item in re.findall(r"<item>(.*?)</item>", rss, re.S):
    g = re.search(r"<guid>(.*?)</guid>", item, re.S)
    p = re.search(r"<pubDate>(.*?)</pubDate>", item, re.S)
    if not g: continue
    gid = re.findall(r"(\d+)", g.group(1))[-1]
    try: pub = email.utils.parsedate_to_datetime(p.group(1).strip())
    except Exception: pub = None
    if gid in done: continue
    if cut and pub and pub <= cut: continue
    blog_new.append(gid)

# 2. 스레드
th_new = []
cut_t = parse_kst(st.get("threads_cutoff"))
done_t = set(st.get("threads_posted", [])) | set(st.get("threads_skipped", []))
pr = subprocess.run(["python3", os.path.join(D, "fetch_threads.py")], capture_output=True, text=True, timeout=90)
if pr.returncode != 0:
    th_new = None
else:
    for p in json.loads(pr.stdout):
        t = datetime.datetime.fromisoformat(p["taken_at_kst"]).replace(tzinfo=K)
        if p["code"] in done_t: continue
        if cut_t and t < cut_t: continue
        th_new.append(p["code"])

if not blog_new and th_new == []:
    print("NONE"); sys.exit(1)
print("NEW blog=%s threads=%s" % (blog_new, "?" if th_new is None else th_new))
sys.exit(0)
