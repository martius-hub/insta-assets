"""Upload images to public repo martius-hub/insta-assets via git and write raw URLs JSON.
Usage (shell tool with credentials [{"provider":"github"}]):
  python3 gh_urls.py <repo_subdir e.g. essay/261110_DfXXX, art/No.09, art/No.09/reel; auto-classified> <out_urls.json> img1.jpg img2.jpg ...
Auto push to this repo only is user-approved (2026-11-02)."""
import sys, subprocess, json, os, shutil, time, urllib.request
import re
sub, out, files = sys.argv[1], sys.argv[2], sys.argv[3:]

def classify(sub, files):
    """Auto-classify into the repo's folder rules (2026-11-17, user approved).
    essay/YYMMDD_<id> | art/No.NN | art/No.NN/reel. Anything else is refused."""
    s = sub.strip("/")
    if s.startswith(("dc-cards", "archive")):
        print("REFUSED path (protected):", s); sys.exit(3)
    if re.fullmatch(r"essay/\d{6}_[\w-]+", s): return s
    if re.fullmatch(r"\d{6}_[A-Za-z][\w-]+", s): return "essay/" + s
    reel = s.endswith("reel") or any(f.lower().endswith(".mp4") for f in files)
    m = re.search(r"No\.?(\d+)|art_(\d+)", s)
    if not m:
        for f in files:
            m = re.search(r"art_(\d+)", os.path.basename(f))
            if m: break
    if m and (s.startswith("art") or re.match(r"\d{6}/", s) or s.startswith("art_") or s == "reel" or re.fullmatch(r"\d{6}/reel", s)):
        n = int(m.group(1) or m.group(2))
        return f"art/No.{n:02d}" + ("/reel" if reel else "")
    print("REFUSED path (no rule matches):", s); sys.exit(3)

orig = sub; sub = classify(sub, files)
if sub != orig: print(f"CLASSIFIED {orig} -> {sub}")
R = "/tmp/insta-assets"
def run(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode: print("FAIL:", c, r.stdout[-400:], r.stderr[-400:]); sys.exit(1)
    return r.stdout
ca = os.environ.get("SSL_CERT_FILE", "")
cfg = f'-c http.sslCAInfo="{ca}"' if ca else ""
if os.path.isdir(R + "/.git"): run(f'git -C {R} {cfg} pull -q origin main')
else:
    shutil.rmtree(R, ignore_errors=True)
    run(f'git {cfg} clone -q https://github.com/martius-hub/insta-assets.git {R}')
os.makedirs(f"{R}/{sub}", exist_ok=True); urls = []
for f in files:
    name = os.path.basename(f); shutil.copy(f, f"{R}/{sub}/{name}")
    urls.append(f"https://raw.githubusercontent.com/martius-hub/insta-assets/main/{sub}/{name}")
run(f'git -C {R} add -- "{sub}"')
if run(f'git -C {R} status --porcelain').strip():
    run(f'git -C {R} -c user.name=martius-hub -c user.email=272987395+martius-hub@users.noreply.github.com commit -q -m "add {sub}"')
    run(f'git -C {R} {cfg} push -q origin main')
json.dump(urls, open(out, 'w'))
bad = []
for u in urls:
    for i in range(8):
        try:
            with urllib.request.urlopen(u, timeout=20) as resp:
                if resp.status == 200: break
        except Exception: pass
        time.sleep(8)
    else: bad.append(u)
if bad: print("NOT_READY", bad); sys.exit(2)
print("\n".join(urls))
