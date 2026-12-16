"""python3 publish.py urls.json caption.txt  -> publishes a carousel (2-20 images) to vividvivace.
Route: Instagram API with Facebook Login, graph.facebook.com, IG user 17841479832230901 (Page Martius 1410852088782648).
Auth: system user token (no expiry) injected automatically for graph.facebook.com. Never handle the token.
Old Instagram Login route (graph.instagram.com, 60-day token) kept in publish_iglogin_backup.py.
urls.json: list of public image URLs in order (from gh_urls.py raw GitHub URLs).
Rate limit (code 4/17/32/613 or subcode 2207051) at publish or confirm step: the script checks the
recent media list for the same caption first line (posted within 20 min). Found -> prints result with
"confirmed_via":"list" and exits 0. Not found -> prints RATE_LIMIT_NOT_FOUND and exits 3 (agent then
follows RUNBOOK: wait 5 min, check list again, retry once). Never re-publishes by itself. (2026-11-04)"""
import sys, json, time, urllib.request, urllib.parse, urllib.error
V="https://graph.facebook.com/v23.0"; IG="17841479832230901"
RL_CODES={4,17,32,613}
class RateLimit(Exception): pass
def call(req):
    try: return json.loads(urllib.request.urlopen(req).read())
    except urllib.error.HTTPError as e:
        body=e.read().decode()
        try: err=json.loads(body).get("error",{})
        except Exception: err={}
        if err.get("code") in RL_CODES or err.get("error_subcode")==2207051: raise RateLimit(body)
        print("ERR",e.code,body); sys.exit(1)
def find_in_list(cap):
    first=cap.splitlines()[0].strip(); now=time.time()
    for attempt in range(2):
        try:
            d=get(f"/{IG}/media?fields=permalink,caption,timestamp,media_type,children%7Bid%7D&limit=10")["data"]
            break
        except RateLimit:
            if attempt: return None
            time.sleep(60)
    for i,m in enumerate(d):
        try: recent=now-(time.mktime(time.strptime(m["timestamp"][:19],"%Y-%m-%dT%H:%M:%S"))-time.timezone)<1200
        except Exception: recent=i<3
        if (m.get("caption") or "").splitlines()[:1]==[first] and recent:
            return {"permalink":m["permalink"],"images":len(m.get("children",{}).get("data",[])),"newlines":"\n" in m["caption"],"confirmed_via":"list"}
    return None
def post(path,data): return call(urllib.request.Request(V+path,data=urllib.parse.urlencode(data).encode(),method="POST"))
def get(path): return call(urllib.request.Request(V+path))
if __name__=="__main__":
    urls=json.load(open(sys.argv[1])); cap=open(sys.argv[2],encoding='utf-8').read().strip()
    import re as _re
    bad=[u for u in urls if not _re.search(r'_\d{2}\.(jpg|jpeg|png)$',u.split('?')[0])]
    if bad: print("ERR non-card file in urls (only *_NN.jpg/png allowed):",bad); sys.exit(4)
    kids=[post(f"/{IG}/media",{"image_url":u,"is_carousel_item":"true"})["id"] for u in urls]
    c=post(f"/{IG}/media",{"media_type":"CAROUSEL","children":",".join(kids),"caption":cap})["id"]
    for _ in range(40):
        s=get(f"/{c}?fields=status_code")["status_code"]
        if s=="FINISHED": break
        if s in("ERROR","EXPIRED"): print("ERR container",s); sys.exit(1)
        time.sleep(4)
    try:
        pid=post(f"/{IG}/media_publish",{"creation_id":c})["id"]
        m=get(f"/{pid}?fields=permalink,media_type,children%7Bid%7D,caption")
        print(json.dumps({"permalink":m["permalink"],"images":len(m["children"]["data"]),"newlines":"\n" in m["caption"]}))
    except RateLimit as e:
        time.sleep(10); r=find_in_list(cap)
        if r: print(json.dumps(r,ensure_ascii=False))
        else: print("RATE_LIMIT_NOT_FOUND",str(e)[:300]); sys.exit(3)
