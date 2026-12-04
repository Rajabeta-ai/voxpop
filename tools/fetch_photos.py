"""Fetches each player's lead photo from Wikipedia (free-licensed pictures on Wikimedia Commons) and its credit line.
Three batched API calls, then slow downloads, waiting whenever the site says 429.
Usage: python3 tools/fetch_photos.py "Virat Kohli" "MS Dhoni" ...   or   --file "slug=File:Name.jpg" to pin a specific Commons file."""
import json, re, subprocess, sys, urllib.parse, os, time
UA = "voxpop-prototype/0.1 (static quiz page)"
API = "https://en.wikipedia.org/w/api.php?"
def get(url, binary=False):
    for attempt in range(6):
        r = subprocess.run(["curl", "-sL", "--max-time", "60", "-A", UA, "-w", "\n%{http_code}", url], capture_output=True).stdout
        body, _, code = r.rpartition(b"\n")
        if code == b"200" and body: return body
        time.sleep(30 if code == b"429" else 5)
    raise SystemExit(f"gave up on {url[:90]} ({code})")
slug = lambda n: re.sub(r"[^a-z]+", "-", n.lower()).strip("-")
strip = lambda h: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h or "")).strip()
credits = json.load(open("img/credits.json")) if os.path.exists("img/credits.json") else {}
args = sys.argv[1:]; pinned = {}
if args and args[0] == "--file":
    pinned = dict(a.split("=", 1) for a in args[1:]); files = pinned
else:
    d = json.loads(get(API + urllib.parse.urlencode({"action": "query", "format": "json", "prop": "pageimages", "piprop": "name", "redirects": "1", "titles": "|".join(args)})))
    back = {r["to"]: r["from"] for r in d["query"].get("redirects", [])}
    files = {}
    for p in d["query"]["pages"].values():
        name = back.get(p["title"], p["title"])
        if "pageimage" in p: files[slug(name)] = "File:" + p["pageimage"]
        else: print("NO IMAGE", name)
    names = {slug(back.get(p["title"], p["title"])): back.get(p["title"], p["title"]) for p in d["query"]["pages"].values()}
time.sleep(2)
m = json.loads(get(API + urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "extmetadata|url|size", "iiurlwidth": "640", "titles": "|".join(files.values())})))
norm = {n["to"]: n["from"] for n in m["query"].get("normalized", [])}
info = {norm.get(p["title"], p["title"]).replace("_", " "): p.get("imageinfo", [{}])[0] for p in m["query"]["pages"].values()}
for s, f in files.items():
    ii = info.get(f.replace("_", " "), {}); em = ii.get("extmetadata", {})
    if not ii.get("thumburl"): print("NO INFO", s, f); continue
    out = f"img/{s}.jpg"
    time.sleep(2.5)
    open(out, "wb").write(get(ii["thumburl"]))
    credits[s] = {"file": f[5:], "author": strip(em.get("Artist", {}).get("value"))[:90], "licence": strip(em.get("LicenseShortName", {}).get("value")), "page": ii.get("descriptionurl", "")}
    json.dump(credits, open("img/credits.json", "w"), indent=1, ensure_ascii=False)
    print(f"{s:22s} {os.path.getsize(out)//1024:4d} KB  {ii.get('thumbwidth')}x{ii.get('thumbheight')} (orig {ii.get('width')}x{ii.get('height')})  {credits[s]['licence']:14s} {credits[s]['author'][:36]}", flush=True)
