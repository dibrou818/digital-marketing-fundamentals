"""Write videos/index.html (the explainer-video gallery player) for all rendered MP4s."""
import json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.expanduser("~/.claude/skills/explainer-video/scripts/make_video.py")
src = open(SCRIPT).read().split("if __name__ == '__main__':")[0]
g = {"__name__": "player", "__file__": SCRIPT}
exec(compile(src, SCRIPT, "exec"), g)

spec = json.load(open(os.path.join(ROOT, "video", "spec.json")))
T = dict(g["THEMES"].get(spec.get("theme", "light"))); T.update(spec.get("colors", {}))
made = []
for v in spec["videos"]:
    f = os.path.join(ROOT, "videos", v["id"] + ".mp4")
    if not os.path.exists(f):
        continue
    out = subprocess.run([g["FF"], "-i", f], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out).groups()
    made.append({"id": v["id"], "title": v["title"], "file": v["id"] + ".mp4",
                 "dur": round(int(h) * 3600 + int(m) * 60 + float(s), 1)})
open(os.path.join(ROOT, "videos", "index.html"), "w").write(g["PLAYER"] % {
    "title": spec["title"], "sub": spec["subtitle"], "vids": json.dumps(made, ensure_ascii=False),
    "bg": T["bg"], "ink": T["ink"], "accent": T["accent"]})
print("player:", len(made), "videos,", round(sum(m["dur"] for m in made) / 60, 1), "min")
