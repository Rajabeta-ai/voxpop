"""Builds dist/: page.html (the body the Artifact publishes) and index.html (the same page as a standalone site), plus the photos."""
import json, os, shutil, glob
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(root); os.makedirs("dist/img", exist_ok=True)
# Round contents that depend on which photos exist.
EXTRA = {"act-dhoni": "ms-dhoni", "act-sachin": "sachin-tendulkar", "act-yuvraj": "yuvraj-singh"}
EYES = [["virat-kohli", "eyes"], ["ms-dhoni", "eyes"], ["rohit-sharma", "eyes"], ["lasith-malinga", "hair"], ["jasprit-bumrah", "smile"], ["kapil-dev", "mo"],
        ["muttiah-muralitharan", "eyes"], ["ravindra-jadeja", "beard"], ["kuldeep-yadav", "hair"], ["rahul-dravid", "eyes"], ["hardik-pandya", "eyes"], ["sachin-tendulkar", "hair"]]
HEADS = [["act-dhoni", "Sweep shot, blue kit"], ["act-sachin", "Test whites, straight bat"], ["act-yuvraj", "Left-hander, purani India kit"],
         ["virat-kohli", "Test whites"], ["lasith-malinga", "Sri Lanka ka flag"], ["shikhar-dhawan", "Camera ke peeche"]]
JOBS = [["shubman-gill", "India ka ODI captain"], ["mohammed-shami", "India ka fast bowler"], ["zaheer-khan", "India ka left-arm fast bowler"],
        ["kapil-dev", "1983 World Cup jeetne wala captain"], ["yuvraj-singh", "2011 World Cup ka Player of the Tournament"], ["ms-dhoni", "World Cup jeetne wala captain"]]
data = {"HAVE": sorted(os.path.basename(f)[:-4] for f in glob.glob("img/*.jpg")), "FACES": json.load(open("img/faces.json")), "CREDITS": json.load(open("img/credits.json")), "EXTRA": EXTRA, "EYES": EYES, "HEADS": HEADS, "JOBS": JOBS}
page = open("page.html").read()
for k, v in data.items():
    a = "/*%s*/" % k; i = page.index(a); j = page.index("/*END*/", i)
    page = page[:i] + json.dumps(v, ensure_ascii=False) + page[j + 7:]
open("dist/page.html", "w").write(page)
for f in glob.glob("dist/img/*.jpg"): os.remove(f)
for f in glob.glob("img/*.jpg"): shutil.copy(f, "dist/img/")
shell = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover, user-scalable=no"><meta name="robots" content="noindex"><style>:root{color-scheme:light;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px);box-sizing:border-box}body{margin:0;font:14px system-ui,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style>'
head, _, rest = page.partition("<main")
open("dist/index.html", "w").write(shell + head + "</head><body><main" + rest + "</body></html>")
# docs/ is the copy GitHub Pages serves.
shutil.rmtree("docs", ignore_errors=True); shutil.copytree("dist", "docs"); os.remove("docs/page.html"); open("docs/.nojekyll", "w").close()
print("built", len(page) // 1024, "KB page,", len(glob.glob("dist/img/*.jpg")), "photos")
