# Digital Marketing Fundamentals — Study Site

Revision site for the IÉSEG course *Digital Marketing Fundamentals* (Marketing Major, 2026/27).

- **Website:** lessons for every session, practice questions and a formula sheet (`index.html`, `lessons/`, `practice.html`)
- **Videos:** one narrated explainer per session plus an exam recap (`videos/`, player at `videos/index.html`)
- **Full notes:** [`cours.md`](cours.md), which covers every slide, including the content of image-only slides

## Rebuild

```bash
pip install markdown
python tools/build_site.py          # regenerates the HTML from cours.md
```

The videos are generated from `video/spec.json` with the explainer-video toolkit (edge-tts voice, ffmpeg).
