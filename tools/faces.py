"""Finds the face in each photo (largest frontal face) and writes img/faces.json as fractions [x, y, w, h].
Hand corrections go in OVERRIDE below. Also writes a contact sheet to check the boxes by eye."""
import cv2, glob, json, os, sys
OVERRIDE = {}
if os.path.exists("tools/face_overrides.json"): OVERRIDE = json.load(open("tools/face_overrides.json"))
cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
out = {}; tiles = []
for f in sorted(glob.glob("img/*.jpg")):
    k = os.path.basename(f)[:-4]; im = cv2.imread(f); H, W = im.shape[:2]
    if k in OVERRIDE: box = OVERRIDE[k]
    else:
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        fs = cas.detectMultiScale(g, 1.08, 6, minSize=(int(W * 0.12), int(W * 0.12)))
        if len(fs) == 0: fs = cas.detectMultiScale(g, 1.05, 3, minSize=(int(W * 0.06), int(W * 0.06)))
        if len(fs) == 0: print("no face:", k); box = None
        else:
            x, y, w, h = max(fs, key=lambda b: b[2] * b[3]); box = [round(x / W, 4), round(y / H, 4), round(w / W, 4), round(h / H, 4)]
    if box: out[k] = box
    t = cv2.resize(im, (200, int(200 * H / W)))
    if box: cv2.rectangle(t, (int(box[0] * 200), int(box[1] * t.shape[0])), (int((box[0] + box[2]) * 200), int((box[1] + box[3]) * t.shape[0])), (0, 255, 255), 2)
    canvas = 255 * (cv2.resize(t, (200, 290)) * 0) if False else None
    pad = cv2.copyMakeBorder(t[:290], 0, max(0, 290 - t.shape[0]) + 18, 0, 0, cv2.BORDER_CONSTANT, value=(30, 20, 20))
    cv2.putText(pad, k[:22], (3, 302), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1)
    tiles.append(pad[:308])
json.dump(out, open("img/faces.json", "w"), indent=0)
cols = 10; rows = [cv2.hconcat(tiles[i:i + cols] + [tiles[0] * 0] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
cv2.imwrite(sys.argv[1], cv2.vconcat(rows)); print(len(out), "faces of", len(tiles))
