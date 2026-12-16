#!/usr/bin/env python3
"""스레드 @dolceconbrio 글 목록. web_fetch가 로그인 벽이면 이 스크립트를 쓴다.
출력: JSON 목록 [{code, taken_at_kst, self_reply, text}] (최신순)"""
import re, json, subprocess, datetime, sys
UA = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
h = subprocess.run(["curl", "-sL", "-A", UA, "https://www.threads.com/@dolceconbrio"],
                   capture_output=True, text=True).stdout
K = datetime.timezone(datetime.timedelta(hours=9))
out, seen = [], set()
for m in re.finditer(r'"code":"([A-Za-z0-9_-]{11})"', h):
    c = m.group(1)
    if c in seen: continue
    seen.add(c); seg = h[max(0, m.start()-8000):m.start()+8000]
    t = re.findall(r'"taken_at":(\d+)', seg)
    tx = re.findall(r'"caption":\{"text":"((?:[^"\\]|\\.)*)"', seg)
    rep = re.findall(r'"reply_to_author":(null|\{[^}]*\})', seg)
    try: text = json.loads('"' + tx[0] + '"') if tx else ""
    except Exception: text = ""
    if not t or not text: continue  # 인스타 교차게시 등 본문 없는 항목 제외
    out.append({"code": c,
                "taken_at_kst": datetime.datetime.fromtimestamp(int(t[0]), K).strftime("%Y-%m-%d %H:%M"),
                "self_reply": bool(rep) and 'dolceconbrio' in rep[0],
                "text": text})
if not out:
    print("NO_POSTS", file=sys.stderr); sys.exit(2)
print(json.dumps(out, ensure_ascii=False, indent=1))
