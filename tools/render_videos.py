"""Run the explainer-video renderer, voicing one sentence at a time with retries.

The free edge-tts service randomly drops requests; long narrations then fail.
This wrapper patches the renderer's `tts` so every sentence is a short request
with its own retries, and concatenates the MP3 pieces with shifted timings.

Usage: python tools/render_videos.py video/spec.json OUT_DIR [--only 01 02]
"""
import os, sys

SCRIPT = os.path.expanduser("~/.claude/skills/explainer-video/scripts/make_video.py")

PATCH = r'''
async def tts(text, out):
    import asyncio, re as _re
    parts = [p for p in _re.split(r'(?<=[.!?])\s+', clean(text)) if p.strip()]
    audio, sents, offset = bytearray(), [], 0.0
    for p in parts:
        for attempt in range(40):
            try:
                c = edge_tts.Communicate(p, VOICE, rate=RATE, boundary="SentenceBoundary")
                a, b = bytearray(), []
                async for ch in c.stream():
                    if ch["type"] == "audio": a += ch["data"]
                    elif ch["type"] == "SentenceBoundary":
                        b.append([ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]])
                if not a: raise RuntimeError("empty audio")
                break
            except Exception as e:
                print(f"  tts retry {attempt + 1}: {type(e).__name__}", flush=True)
                await asyncio.sleep(1.5 + attempt % 5)
        else:
            raise RuntimeError("edge-tts kept failing on: " + p)
        if not b: b = [[0.0, len(a) * 8 / 48000, p]]
        sents += [[s + offset, e + offset, t] for s, e, t in b]
        audio += a
        offset += len(a) * 8 / 48000   # 24 kHz / 48 kbit/s mono MP3
    open(out, 'wb').write(audio)
    return sents
'''

src = open(SCRIPT).read()
src = src.replace("if __name__ == '__main__':", PATCH + "\nif __name__ == '__main__':", 1)
# sync bullet i with sentence i+2 (sentence 1 = intro, sentence 2 = subtitle)
OLD = "S.add(im, a + i * (b - a) / (len(bl) - 1) if len(bl) > 1 else a, 'left', f'b{i}')"
NEW = ("S.add(im, (sents[2 + i][0] + 0.15) if len(sents) >= 2 + len(bl) else "
       "(a + i * (b - a) / (len(bl) - 1) if len(bl) > 1 else a), 'left', f'b{i}')")
assert OLD in src, "renderer changed: bullet timing line not found"
src = src.replace(OLD, NEW, 1)
sys.argv = [SCRIPT] + sys.argv[1:]
exec(compile(src, SCRIPT, "exec"), {"__name__": "__main__", "__file__": SCRIPT})
